from collections import UserDict

from models.user_models import UserCreate, UserResponseWithId
from helpers.data_factory import get_db, get_db_collection
from fastapi import HTTPException, Request
import jwt

from app_constants import DBCollections, TokenParams


def get_user_info(request: Request)->UserResponseWithId:
    # Extract the Authorization header from the request's headers
    authorization_header = request.headers.get("Authorization")

    token = authorization_header.replace("Bearer ", "")
    
    # Now you have the user information from the JWT token's payload
    email = get_user_email(token=token)

    return get_user_info_by_email(email_address=email)


def get_user_info_by_email(email_address = str)->UserResponseWithId:
    query = {"email": email_address}
    # Find the document that matches the query
    query_result = get_db_collection(DBCollections.USERS_COLLECTION).find_one(query)
    del query_result["security"]
    query_result["id"] = str(query_result.pop("_id"))

    return UserResponseWithId(**query_result, password="")


def get_user_email(token = str):
    payload = jwt.decode(token, TokenParams.SECRETE_KEY, algorithms=[TokenParams.ALGORITHM])
    
    # Now you have the user information from the JWT token's payload
    email = payload.get("sub")
    return email