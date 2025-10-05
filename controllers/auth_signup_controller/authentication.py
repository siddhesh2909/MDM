from datetime import timedelta
from datetime import datetime

from models.login_models import LoginModel

from helpers.data_factory import get_db
from models.auth_models import Token
from fastapi import APIRouter
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
import pymongo
import bcrypt
from app_constants import *
from fastapi.responses import JSONResponse
import jwt



router = APIRouter(
    prefix="/api/v1/auth",
    tags=["User Authentication Controller"]
)


# Authenticate and return an access token
@router.post("/token", response_model=Token)
async def login_for_access_token(auth:LoginModel):
    # connect to the database
    db = get_db()

    user = db[DBCollections.USERS_COLLECTION].find_one({"email": auth.username})

    if user is None:
        return JSONResponse(content={"status": "error", "message": "access denied"}, status_code=status.HTTP_401_UNAUTHORIZED)
    else:
        # Retrieve the stored salt and hashed password from the database for a specific user
        stored_hashed_password = user["security"]["hash"]

        user_input_password = auth.password.encode('utf-8')  # Convert input password to bytes

        # Use bcrypt.checkpw to verify the password
        if not bcrypt.checkpw(user_input_password, stored_hashed_password):
            # Passwords do not match, authentication failed
            return JSONResponse(content={"status": "error", "message": "access denied"}, status_code=status.HTTP_401_UNAUTHORIZED)

                
    access_token = create_access_token(
        data = {
            "sub": user["email"],
            "custom_claim": "bearer_access"
        },
        access_hrs = TokenParams.ACCESS_TOKEN_EXPIRE_HOURS
    )

    refresh_token = create_access_token(
        data = {
            "sub": user["email"],
            "custom_claim": "bearer_refresh"
        },
        access_hrs = TokenParams.REFRESH_TOKEN_EXPIRE_HOURS
    )

    # return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}
    return JSONResponse(content={"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}, status_code=status.HTTP_200_OK)


def create_access_token(data: dict, access_hrs: int):
    to_encode = data.copy()
    to_encode.update({"exp": datetime.utcnow() + timedelta(hours = access_hrs)})
    encoded_jwt = jwt.encode(to_encode, TokenParams.SECRETE_KEY, algorithm = TokenParams.ALGORITHM)
    return encoded_jwt

