from persistance.session_setup_repo import SessionSetupRepo
from models.session_setup import SessionSetup
from typing import Optional, List
import uuid


class SessionSetupService:
    def __init__(self, session_setup_repo: SessionSetupRepo):
        self.session_setup_repo = session_setup_repo

    async def create_session_setup(self, level: str, title: str, description: str, system_prompt: str, starting_message_eng: str, starting_message_ger: str) -> SessionSetup:
        """Create a new session setup"""
        session_setup = SessionSetup(
            id=str(uuid.uuid4()),
            level=level,
            title=title,
            description=description,
            system_prompt=system_prompt,
            starting_message_eng=starting_message_eng,
            starting_message_ger=starting_message_ger
        )
        
        await self.session_setup_repo.create(session_setup)
        return session_setup

    async def get_session_setup(self, session_setup_id: str) -> Optional[SessionSetup]:
        """Get session setup by ID"""
        return await self.session_setup_repo.get(session_setup_id)

    async def get_session_setups_by_level(self, level: str) -> List[SessionSetup]:
        """Get all session setups for a specific level"""
        return await self.session_setup_repo.get_by_level(level)

    async def get_all_session_setups(self) -> List[SessionSetup]:
        """Get all session setups"""
        return await self.session_setup_repo.get_all()

    async def create_default_session_setups(self):
        """Create default session setups for different levels"""
        default_setups = [
            {
                "level": "beginner",
                "title": "Basic Conversation",
                "description": "Learn basic greetings and everyday conversations",
                "system_prompt": "You are a patient language teacher helping a beginner student. Use simple vocabulary and short sentences. Focus on basic greetings, introductions, and common phrases.",
                "starting_message_eng": "Hello! Welcome to your basic conversation session. Let's start with simple greetings and everyday phrases. Feel free to ask me anything!",
                "starting_message_ger": "Hallo! Willkommen zu deiner Grundkonversationssitzung. Lass uns mit einfachen Begrüßungen und alltäglichen Phrasen beginnen. Frag mich gerne alles!"
            },
            {
                "level": "intermediate",
                "title": "Daily Life",
                "description": "Practice conversations about daily activities and routines",
                "system_prompt": "You are an encouraging language teacher for intermediate students. Use more complex sentences and vocabulary. Focus on daily activities, hobbies, and personal experiences.",
                "starting_message_eng": "Welcome to your daily life conversation session! Today we'll practice talking about your daily routines, hobbies, and personal experiences. What would you like to discuss?",
                "starting_message_ger": "Willkommen zu deiner Alltagsgesprächssitzung! Heute üben wir, über deine täglichen Routinen, Hobbys und persönlichen Erfahrungen zu sprechen. Worüber möchtest du reden?"
            },
            {
                "level": "advanced",
                "title": "Complex Topics",
                "description": "Discuss complex topics and express opinions",
                "system_prompt": "You are an advanced language teacher. Use sophisticated vocabulary and complex sentence structures. Engage in discussions about current events, culture, and abstract concepts.",
                "starting_message_eng": "Welcome to your advanced conversation session! We'll explore complex topics, current events, and cultural discussions. Feel free to express your opinions and engage in deep conversations.",
                "starting_message_ger": "Willkommen zu deiner fortgeschrittenen Gesprächssitzung! Wir werden komplexe Themen, aktuelle Ereignisse und kulturelle Diskussionen erkunden. Drücke gerne deine Meinung aus und führe tiefgehende Gespräche."
            }
        ]
        
        created_setups = []
        for setup_data in default_setups:
            setup = await self.create_session_setup(
                level=setup_data["level"],
                title=setup_data["title"],
                description=setup_data["description"],
                system_prompt=setup_data["system_prompt"],
                starting_message_eng=setup_data["starting_message_eng"],
                starting_message_ger=setup_data["starting_message_ger"]
            )
            created_setups.append(setup)
        
        return created_setups


