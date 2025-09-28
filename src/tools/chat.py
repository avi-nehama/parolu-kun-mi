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

# Create Redis client for AWS ElastiCache Valkey serverless
def create_memory():
    """Create memory with Redis fallback to MemorySaver"""
    logger.info("Attempting to create Redis client for AWS ElastiCache Valkey serverless")
    
    # Create Redis client for AWS ElastiCache Valkey serverless
    redis_client = redis.Redis(
        host="my-redis",
        port=6379,
        decode_responses=True,
        ssl=True,
        ssl_cert_reqs=None,
        socket_connect_timeout=5,
        socket_timeout=5,
        retry_on_timeout=True,
        health_check_interval=30
    )
    
    # Test the connection
    redis_client.ping()
    logger.info("✅ Redis client connected successfully")
    return RedisSaver(redis_client)
    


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
