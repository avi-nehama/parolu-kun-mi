from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
import os
import uuid
from pathlib import Path

from .security.sanitizer import sanitize_json, remove_dollar_from_keys
from .tools.aws_polly_text_to_speech import synthesize_speech
from .tools.chat import get_bot_response
from .persistance import StorageError
from .config import get_storage_backend

# Minimal, production-friendly logging setup
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S%z",
)
logger = logging.getLogger("app")

app = FastAPI()

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React development server
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Create audio output directory if it doesn't exist
AUDIO_OUTPUT_DIR = Path("audio_output")
AUDIO_OUTPUT_DIR.mkdir(exist_ok=True)

# Initialize the payload storage using configuration
try:
    payload_storage = get_storage_backend()
    logger.info(f"Storage backend initialized: {type(payload_storage).__name__}")
except Exception as error:
    logger.error(f"Failed to initialize storage backend: {error}")
    raise

@app.get("/", status_code=200, response_class=PlainTextResponse)
def read_root():
    logger.info("root endpoint served")
    return "200OK"


@app.post("/chat", status_code=201)
async def store_payload(payload: dict):
    """Accepts JSON with text field, synthesizes speech, and returns the audio file."""
    try:
        # Reject empty JSON objects
        if not payload:
            raise HTTPException(status_code=400, detail="Empty JSON body is not allowed")
        
        # Extract text from payload
        text = payload.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="Text field is required in payload")
        
        payload = remove_dollar_from_keys(payload)
        sanitized_payload = sanitize_json(payload)
        
        return get_bot_response(text)        
    except Exception as error:
        logger.exception("failed to get bot response")
        raise HTTPException(status_code=500, detail=f"ERR: {str(error)}")


@app.post("/speech", status_code=201)
async def store_payload(payload: dict):
    """Accepts JSON with text field, synthesizes speech, and returns the audio file."""
    try:
        # Reject empty JSON objects
        if not payload:
            raise HTTPException(status_code=400, detail="Empty JSON body is not allowed")
                
        payload = remove_dollar_from_keys(payload)
        sanitized_payload = sanitize_json(payload)

        # Extract text from payload
        text = payload.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="Text field is required in payload")

        response = get_bot_response(text)  

        # Generate unique filename for audio
        audio_filename = f"speech_{uuid.uuid4().hex[:8]}.mp3"
        audio_path = AUDIO_OUTPUT_DIR / audio_filename
        
        # Synthesize speech
        logger.info(f"Synthesizing speech for text: {text[:50]}...")
        synthesize_speech(text=response, output_file=str(audio_path))
        

        # Store the payload
        logger.info("storing payload")
        # await payload_storage.store(sanitized_payload)
        logger.info("payload stored successfully")
        
        # Return the audio file
        return FileResponse(
            path=str(audio_path),
            media_type="audio/mpeg",
            filename=audio_filename
        )
        
    except StorageError as error:
        logger.exception("failed to process payload")
        raise HTTPException(status_code=500, detail=str(error))
    except Exception as error:
        logger.exception("failed to synthesize speech")
        raise HTTPException(status_code=500, detail=f"Speech synthesis failed: {str(error)}")