from persistance.session_setup_repo import SessionSetupRepo
from models.session_setup import SessionSetup
from typing import Optional, List
import uuid

import logging 

logger = logging.getLogger("app")

class SessionSetupService:
    def __init__(self, session_setup_repo: SessionSetupRepo):
        self.session_setup_repo = session_setup_repo

    async def create_session_setup(self, level: str, title: str, description: str, system_prompt: str, starting_message_eng: str, starting_message_ger: str, vocabulary: list[dict] = None) -> SessionSetup:
        """Create a new session setup"""
        if vocabulary is None:
            vocabulary = []
            
        session_setup = SessionSetup(
            id=str(uuid.uuid4()),
            level=level,
            title=title,
            description=description,
            system_prompt=system_prompt,
            starting_message_eng=starting_message_eng,
            starting_message_ger=starting_message_ger,
            vocabulary=vocabulary
        )
        
        await self.session_setup_repo.create(session_setup)
        logger.info(f"Session setup created with id: {session_setup.id}" and f"Vocabulary: {vocabulary}")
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
                "starting_message_ger": "Hallo! Willkommen zu deiner Grundkonversationssitzung. Lass uns mit einfachen Begrüßungen und alltäglichen Phrasen beginnen. Frag mich gerne alles!",
                "vocabulary": [
                    {
                        "word": "Hello",
                        "German": "Hallo"
                    },
                    {
                        "word": "Goodbye",
                        "German": "Tschüss"
                    },
                    {
                        "word": "My name is",
                        "German": "Mein Name ist"
                    },
                    {
                        "word": "I'm from",
                        "German": "Ich komme aus"
                    },
                    {
                        "word": "How are you?",
                        "German": "Wie geht es Ihnen?"
                    }
                ]
            },
            {
                "level": "intermediate",
                "title": "At the airport",
                "description": "Practice conversations about checking in and flying",
                "system_prompt": "Use basic sentences and vocabulary. Focus on airport conversations.",
                "starting_message_eng": "Hello, how can I help you?",
                "starting_message_ger": "Hallo, wie kann ich Ihnen helfen?",
                "vocabulary": [
                    {
                        "word": "Check-in",
                        "German": "Einchecken"
                    },
                    {
                        "word": "Boarding pass",
                        "German": "Bordkarte"
                    },
                    {
                        "word": "Passport",
                        "German": "Reisepass"
                    },
                    {
                        "word": "Luggage",
                        "German": "Gepäck"
                    },
                    {
                        "word": "Flight",
                        "German": "Flug"
                    },
                    {
                        "word": "Gate",
                        "German": "Gate"
                    },
                    {
                        "word": "Departure",
                        "German": "Abflug"
                    },
                    {
                        "word": "Arrival",
                        "German": "Ankunft"
                    }
                ]
            },
            {
                "level": "intermediate",
                "title": "Arriving at hotel reception",
                "description": "Learn about hotel reception and check-in",
                "system_prompt": "You are a hotel receptionist, help a tourist with his luggage and check-in",
                "starting_message_eng": "Hello and welcome to our hotel!",
                "starting_message_ger": "Hallo und willkommen in unserem Hotel!",
                "vocabulary": [
                    {
                        "word": "Hotel",
                        "German": "Hotel"
                    },
                    {
                        "word": "Reception",
                        "German": "Rezeption"
                    },
                    {
                        "word": "Check-in",
                        "German": "Einchecken"
                    },
                    {
                        "word": "Room",
                        "German": "Zimmer"
                    },
                    {
                        "word": "Key",
                        "German": "Schlüssel"
                    },
                    {
                        "word": "Luggage",
                        "German": "Gepäck"
                    },
                    {
                        "word": "Reservation",
                        "German": "Reservierung"
                    },
                    {
                        "word": "Breakfast",
                        "German": "Frühstück"
                    },
                    {
                        "word": "WiFi",
                        "German": "WLAN"
                    }
                ]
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
                starting_message_ger=setup_data["starting_message_ger"],
                vocabulary=setup_data["vocabulary"]
            )
            created_setups.append(setup)
        
        return created_setups


