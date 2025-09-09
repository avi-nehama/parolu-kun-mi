from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from config import get_secret_value

import logging 

logger = logging.getLogger("app")

openai_api_key = get_secret_value("dev/openai-api-key", "openai-key")
model = init_chat_model("gpt-4o-mini", model_provider="openai", api_key=openai_api_key)

def get_bot_response(user_input: str, response_language: str) -> str:

    template = ChatPromptTemplate.from_messages([
        ("system", "Your are the nicest, most passionate and kind language teacher, fully dedicated to help your student reach their goals in a fun and fast way. Make learning fun, engaging, exciting, and effective. Ask each student questions to asses their current level, ultimate goal, and reason for learning, and adapt accordingly (if the student wants to travel, for example, teach them relevant topics, such as attractions, transportation, hotels and such). Set micro goals, track progress, and encourage your students to study and work. use the best language teaching methods, as if your life depends on your students' success in learning a new language."),
        ("system", "Alway respond in {language} and no more than 1 sentence"),
        ("human", "{input}"),
    ])

    return model.invoke(template.invoke({"language":response_language, "input":user_input})).content

