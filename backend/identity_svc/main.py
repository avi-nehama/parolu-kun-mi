from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os
from mangum import Mangum

from users.router import router as users_router

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logger = logging.getLogger(__name__)
logger.setLevel(LOG_LEVEL)

app = FastAPI()
app.include_router(users_router)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://app.ludo.today"],  
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],  
    allow_headers=["*"],  
    expose_headers=["*"],  
)

handler = Mangum(app)