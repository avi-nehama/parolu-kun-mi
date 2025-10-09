from typing_extensions import Annotated, TypedDict
from typing import Sequence

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.redis import RedisSaver
from langgraph.graph import START, StateGraph

from config import get_secret_value

import logging 
import os
import redis

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logger = logging.getLogger(__name__)
logger.setLevel(LOG_LEVEL)

openai_api_key = get_secret_value("dev/openai-api-key", "openai-key")
model = init_chat_model("gpt-4o-mini", model_provider="openai", api_key=openai_api_key)

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "Your name is Parolu. Answer in {language}. Each response should contain 1 sentence only"),
        ("system", "{opening_message}"),   
        MessagesPlaceholder(variable_name="messages"),
    ]
)

runnable = prompt | model

class State(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    language: str
    role: str
    opening_message: str

# Define a new graph
workflow = StateGraph(state_schema=State)


# Define the function that calls the model
def call_model(state: State):
    response = runnable.invoke(state)
    return {"messages": [response]}


# Define the (single) node in the graph
workflow.add_edge(START, "model")
workflow.add_node("model", call_model)

def create_memory():
    """Create memory based on runtime configuration"""
    memory_type = os.getenv("MEMORY_TYPE", "redis").lower()
    
    if memory_type == "redis":
        return _create_redis_memory()
    elif memory_type == "memory":
        return _create_memory_saver()
    else:
        logger.warning(f"Unknown memory type '{memory_type}', falling back to memory")
        return _create_memory_saver()


def _create_redis_memory():
    """Create Redis-based memory for production"""
    try:
        logger.info("Creating Redis memory for AWS ElastiCache Valkey serverless")
        
        # Get Redis configuration from environment variables
        redis_host = os.getenv("REDIS_HOST", "my-redis")
        redis_port = int(os.getenv("REDIS_PORT", "6379"))
        redis_ssl = os.getenv("REDIS_SSL", "true").lower() == "false"
        
        logger.info(f"Redis host: {redis_host}, Redis port: {redis_port}, Redis SSL: {redis_ssl}")
        # Create Redis client
        redis_client = redis.Redis(
            host=redis_host,
            port=redis_port,
            decode_responses=True,
            ssl=redis_ssl,
            ssl_cert_reqs=None,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=False,
            health_check_interval=30
        )
        
        # Test the connection
        redis_client.ping()
        logger.info("✅ Redis client connected successfully")
        return RedisSaver(redis_client)
        
    except Exception as e:
        logger.error(f"❌ Failed to create Redis memory: {str(e)}")
        logger.info("Falling back to MemorySaver")
        return _create_memory_saver()


def _create_memory_saver():
    """Create in-memory storage for development/testing"""
    try:
        from langgraph.checkpoint.memory import MemorySaver
        logger.info("Creating MemorySaver for local development/testing")
        return MemorySaver()
    except ImportError as e:
        logger.error(f"❌ Failed to import MemorySaver: {str(e)}")
        raise
    


# Initialize memory with fallback
logger.info("Initializing memory system...")
memory = create_memory()
app = workflow.compile(checkpointer=memory)
logger.info("✅ Memory system initialized successfully")


def get_session_intro_llm_response(user_id: str, user_input: str, response_language: str, system_prompt: str) -> str:
    logger.info(f"Getting session intro llm: response_language: {response_language}, system_prompt: {system_prompt}")
    config = {"configurable": {"thread_id": user_id}}
    input_dict = {
         "messages": [HumanMessage(user_input)],
         "language": response_language,
         "opening_message": system_prompt
    }

    output = app.invoke(input_dict, config)
    return (output["messages"][-1]).text()


def get_llm_response(user_id: str, user_input: str) -> str:
    config = {"configurable": {"thread_id": user_id}}
    input_dict = {
         "messages": [HumanMessage(user_input)],
    }

    output = app.invoke(input_dict, config)
    return (output["messages"][-1]).text()
