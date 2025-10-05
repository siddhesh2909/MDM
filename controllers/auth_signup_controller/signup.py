from dataclasses import Field

from helpers.data_factory import get_db, get_db_collection

from models.user_models import Permission, UserCreate, UserCreateRequest, UserInResponse
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from fastapi import Depends
from pydantic import BaseModel
import pymongo
import bcrypt
import uuid
import helpers.dependency
from app_constants import *


router = APIRouter(
    prefix="/api/v1/signup",
    tags=["Sign Up Controller"]
)


# Create a new user
@router.post("/signup", response_model=UserInResponse)
def register_user(user_request: UserCreateRequest):
    # Clears permissions and adds a default Viewer Permission to all Sites
    user = UserCreate(**user_request.model_dump(), permissions=[Permission(groupId=Defaults.DEFAULT_GROUP_ID, access=AccessTypes.VIEWER)])

    user_dict = user.model_dump()
    password = user_dict["password"].encode('utf-8')    # Convert password to bytes
    salt = bcrypt.gensalt()  # Generate a random salt
    security = {
        "hash": bcrypt.hashpw(password, salt),
        "salt": salt,
    }
    # Not recommend to store user info and passwords together. (this is a personal project)
    user_dict["security"] = security
    del user_dict["password"]

    # connect to the database
    db_collection = get_db_collection(DBCollections.USERS_COLLECTION, create_if_null = True)

    # check if user exists
    query = {"email": user.email}
    # Find the document that matches the query
    query_result = db_collection.find_one(query)
    if query_result:
        return JSONResponse(content={"status": "error", "message": "user already exists"}, status_code=409)


    # Insert data into the collection
    user_dict["_id"] = str(uuid.uuid4())
    insert_result = db_collection.insert_one(user_dict)

    user_id = str(insert_result.inserted_id)
    return {**user.model_dump(), "id": user_id}
