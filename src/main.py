from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
import os
from mangum import Mangum

from security.sanitizer import sanitize_json, remove_dollar_from_keys
from tools.aws_polly_text_to_speech import synthesize_speech
from config import get_storage_backend
from users.router import router as users_router
from services.user_settings_service import UserSettingsService
from persistance.user_settings_repo import UserSettingsRepo
from services.session_setup_service import SessionSetupService
from services.chat_service import get_bot_response as get_bot_response
from persistance.session_setup_repo import SessionSetupRepo
from services.practice_session_service import PracticeSessionService, InvalidPracticeSessionStatusError, PracticeSessionNotFoundError, CompletedPracticeSessionModificationError
from persistance.practice_session_repo import PracticeSessionRepo
from users.users_repo import UsersRepo

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logger = logging.getLogger(__name__)
logger.setLevel(LOG_LEVEL)

app = FastAPI()
app.include_router(users_router)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],  
    allow_headers=["*"],  
    expose_headers=["*"],  
)

# Initialize the payload storage using configuration
try:
    payload_storage = get_storage_backend()
    logger.info(f"Storage backend initialized: {type(payload_storage).__name__}")
except Exception as error:
    logger.error(f"Failed to initialize storage backend: {error}")
    raise

users_repo = UsersRepo()
user_settings_repo = UserSettingsRepo()
session_setup_repo = SessionSetupRepo()
practice_session_repo = PracticeSessionRepo()

@app.get("/", status_code=200, response_class=PlainTextResponse)
def read_root():
    logger.info("root endpoint served")
    response = PlainTextResponse(content="200OK", status_code=200)
    logger.info(f"Response: {response}")
    return response


@app.post("/chat", status_code=201)
async def get_chat_response(payload: dict):
    """Accepts JSON with text field, synthesizes speech, and returns the audio file."""
    try:
        # Reject empty JSON objects
        if not payload:
            raise HTTPException(status_code=400, detail="Empty JSON body is not allowed")

        payload = remove_dollar_from_keys(payload)
        sanitized_payload = sanitize_json(payload)

        user_id = sanitized_payload.get("user_id", "")

        if not user_id:
            raise HTTPException(status_code=400, detail="User id is required in payload")

        # Extract text from payload
        text = sanitized_payload.get("text", "")

        session_id = sanitized_payload.get("session_id", None)
        if not session_id:
            raise HTTPException(status_code=400, detail="Session id is required in payload")

        max_length = 50
        text = text[:max_length]
        chat_response = await get_bot_response(user_id=user_id, session_id=session_id, user_input=text)

        chat_practice_language = sanitized_payload.get("practice_language")
        if not chat_practice_language:
            raise HTTPException(status_code=400, detail="Practice language is required in payload")
        
        audio_url = synthesize_speech(text=chat_response, language=chat_practice_language)
        
        from fastapi.responses import JSONResponse
        response = JSONResponse(
            content={"text": chat_response, "audio_filename": str(audio_url), "audio_url": audio_url},
            status_code=201
        )
        return response        

    except Exception as error:
        logger.exception("failed to get bot response")
        raise HTTPException(status_code=500, detail=f"ERR: {str(error)}")

@app.get("/user-settings")
async def get_user_settings(user_id: str):
    """Get user settings by user ID"""
    try:
        # Validate the user_id parameter
        if not user_id:
            raise HTTPException(status_code=400, detail="user_id parameter is required")
                
        user_settings_service = UserSettingsService(user_settings_repo)
        user_settings = await user_settings_service.get_user_settings(user_id)
        
        if user_settings:
            return user_settings
        else:
            raise HTTPException(status_code=404, detail=f"User settings not found for user_id: {user_id}")
        
    except HTTPException:
        raise
    except Exception as error:
        logger.exception("failed to get user settings")
        raise HTTPException(status_code=500, detail=f"Error retrieving user settings: {str(error)}")

@app.put("/user-settings", status_code=201)
async def create_user_settings(user_settings: dict):
    """Create user settings"""
    try:
        user_settings_service = UserSettingsService(user_settings_repo)
        return await user_settings_service.create_user_settings(
            user_id=user_settings.get("user_id"),
            mother_tongue=user_settings.get("mother_tongue"),
            practice_language=user_settings.get("practice_language"),
            gender=user_settings.get("gender", "not_specified")
        )
    except Exception as error:
        logger.exception("failed to create user settings")
        raise HTTPException(status_code=500, detail=f"Error creating user settings: {str(error)}")

@app.get("/session-setups", status_code=200)
async def get_session_setups():
    """Get all session setups"""
    session_setup_service = SessionSetupService(session_setup_repo)
    return await session_setup_service.get_all_session_setups()

@app.post("/session-setups/initialize", status_code=201)
async def create_session_setup(session_setup_data: dict):
    """Create a new session setup"""
    session_setup_service = SessionSetupService(session_setup_repo)
    return await session_setup_service.create_default_session_setups()

@app.post("/practice-sessions", status_code=201)
async def create_practice_session(practice_session_data: dict):
    """Create a new practice session"""
    try:
        # Validate required fields
        user_id = practice_session_data.get("user_id")
        session_setup_id = practice_session_data.get("session_setup_id")
        
        if not user_id:
            raise HTTPException(status_code=400, detail="user_id is required")
        if not session_setup_id:
            raise HTTPException(status_code=400, detail="session_setup_id is required")
        
        logger.info(f"Creating practice session for user_id: {user_id}, session_setup_id: {session_setup_id}")
        
        practice_session_service = PracticeSessionService(practice_session_repo, users_repo)
        practice_session = await practice_session_service.create_practice_session(user_id, session_setup_id)
        
        return practice_session
        
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=f"Error creating practice session: {str(error)}")
    except Exception as error:
        logger.exception("failed to create practice session")
        raise HTTPException(status_code=500, detail=f"Error creating practice session: {str(error)}")

@app.get("/practice-sessions")
async def get_practice_sessions(user_id: str = None):
    """Get practice sessions with optional filtering"""
    try:
        practice_session_service = PracticeSessionService(practice_session_repo, users_repo)
        
        if user_id:
            # Get practice sessions for a specific user
            logger.info(f"Getting practice sessions for user_id: {user_id}")
            return await practice_session_service.get_practice_sessions_by_user(user_id)
        else:
            raise HTTPException(status_code=400, detail="At least one filter parameter (user_id, session_setup_id, or status) is required")
        
    except HTTPException:
        raise
    except Exception as error:
        logger.exception("failed to get practice sessions")
        raise HTTPException(status_code=500, detail=f"Error retrieving practice sessions: {str(error)}")

@app.put("/practice-sessions/{practice_session_id}/status", status_code=200)
async def update_practice_session_status(practice_session_id: str, status: str, user_id: str):
    """Update the status of a specific practice session"""
    try:
        practice_session_service = PracticeSessionService(practice_session_repo, users_repo)
        updated_session = await practice_session_service.update_practice_session_status(user_id, practice_session_id, status)
        return updated_session
    except InvalidPracticeSessionStatusError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except PracticeSessionNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except CompletedPracticeSessionModificationError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        logger.exception("failed to update practice session status")
        raise HTTPException(status_code=500, detail=f"Error updating practice session status: {str(error)}")

@app.get("/practice-sessions/{practice_session_id}")
async def get_practice_session(practice_session_id: str):
    """Get a specific practice session by ID"""
    try:
        if not practice_session_id:
            raise HTTPException(status_code=400, detail="practice_session_id is required")
        
        logger.info(f"Getting practice session with id: {practice_session_id}")
        
        practice_session_service = PracticeSessionService(practice_session_repo, users_repo)
        practice_session = await practice_session_service.get_practice_session(practice_session_id)
        
        if practice_session:
            return practice_session
        else:
            raise HTTPException(status_code=404, detail=f"Practice session not found with id: {practice_session_id}")
        
    except HTTPException:
        raise
    except Exception as error:
        logger.exception("failed to get practice session")
        raise HTTPException(status_code=500, detail=f"Error retrieving practice session: {str(error)}")

handler = Mangum(app)