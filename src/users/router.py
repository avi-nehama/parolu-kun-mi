from fastapi import APIRouter
from services.users_service import UsersService, UserExistsError
from persistance.users_repo import UsersRepo
from fastapi import HTTPException
from pydantic import ValidationError
import logging


logger = logging.getLogger("app")
users_repo = UsersRepo()

router = APIRouter(
    prefix="/users", 
    tags=["users"],   
)

@router.post("/", status_code=201)
async def create_user(user: dict):
    """Create a new user"""
    try:  
        users_service = UsersService(users_repo)
        return await users_service.create_user(user)
    except UserExistsError as e:
        raise HTTPException(status_code=202, detail=(str(e)))
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=f"Validation error: {str(e)}")

@router.get("/")
async def get_user(username: str):
    """Get user information by username query parameter"""
    try:
        # Validate the username parameter
        if not username:
            raise HTTPException(status_code=400, detail="username parameter is required")
        
        # Here you would typically fetch user data from your storage backend
        # For now, returning a mock response
        logger.info(f"Getting user information for username: {username}")
        
        user = users_repo.get_by_username(username)
        return {
            "username": username,
            "message": f"User information for {username}",
            "status": "found"
        }
        
    except Exception as error:
        logger.exception("failed to get user information")
        raise HTTPException(status_code=500, detail=f"Error retrieving user: {str(error)}")
