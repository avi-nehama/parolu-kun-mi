from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from config import get_language

import logging 

logger = logging.getLogger("app")

model = init_chat_model("gpt-4o-mini", model_provider="openai")

language = get_language()

def get_bot_response(input: str) -> str:

    template = ChatPromptTemplate.from_messages([
        ("system", "You are a {language} language teacher and we are on the first lesson."),
        ("system", "You are the nicest most welcoming language teacher, you goal is to help the user learn the language by making it fun and engaging."),
        ("system", "Alway respond in {language} and no more than 1 sentence"),
        ("human", "{input}"),
    ])

    return model.invoke(template.invoke({"language":language, "input":input})).content

