from dataclasses import Field

import bcrypt

from helpers.exceptions import DATA_FORMAT_EXCEPTION, NOT_FOUND_EXCEPTION, UNAUTHORIZED_EXCEPTION

from helpers.permissions import has_access, has_organisation_access

from helpers.user_helper import get_user_info

from helpers.data_factory import get_db, get_db_collection
from models.organisation_models import Organisation, OrganisationRequest, OrganisationResponse, OrganisationResponseWithId, OrganisationUpdateRequest, OrganisationUpdateResponse, OrganisationUpdateResponseWithId

from models.user_models import EditUserRequest, Permission, SetType, UserCreate, UserCreateRequest, UserInResponse, UserResponse, UserResponseWithId
from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse
from fastapi import Depends
from pydantic import BaseModel
import helpers.dependency
from app_constants import *


router = APIRouter(
    prefix="/api/v1/organisations",
    tags=["Organisation Controller"] 
)

# Get all users
@router.get("/orgUsers", response_model=OrganisationResponseWithId, dependencies=[Depends(helpers.dependency.JWTBearer())])
def get_all_org_users(request: Request):
    user = get_user_info(request)
    # Allow access to view Users
    has_organisation_access(access_types = [OrgAccessTypes.ADMIN, OrgAccessTypes.OWNER], organisationId= Defaults.DEFAULT_GROUP_ID, user = user)

    user_dict = user.model_dump()

    return UserResponseWithId(**user_dict)


# Get all users
@router.get("/", response_model=list[UserResponseWithId], dependencies=[Depends(helpers.dependency.JWTBearer())])
def get_all_users(request: Request):
    user = get_user_info(request)
    # Allow access to view Users
    has_access(access_types = [AccessTypes.ADMIN, AccessTypes.VIEWER], groupId = Defaults.DEFAULT_GROUP_ID, user = user)

    # connect to the database
    db_collection = get_db_collection(DBCollections.USERS_COLLECTION, create_if_null = True)

    # Find all documents
    query_result = db_collection.find()
    query_array = []

    for result in query_result:
        result["id"] = result["_id"]
        del result["_id"]
        del result["security"]
        query_array.append(result)

    return [UserResponseWithId(**document) for document in query_array] 

# Get user
@router.get("/{user_id}", response_model=UserResponse, dependencies=[Depends(helpers.dependency.JWTBearer())])
def get_user_by_id(user_id:str, request: Request):
    user = get_user_info(request)
    # Allow access
    has_access(access_types = [AccessTypes.ADMIN, AccessTypes.VIEWER], groupId = Defaults.DEFAULT_GROUP_ID,user = user)

    # connect to the database
    db_collection = get_db_collection(DBCollections.USERS_COLLECTION, create_if_null = True)

    query = {"_id": user_id}
    # Find the document that matches the query
    query_result = db_collection.find_one(query)
    if query_result is None:
        raise NOT_FOUND_EXCEPTION
    query_result["id"] = str(query_result.pop("_id"))
    del query_result["security"]

    return UserResponse(**query_result)

# Delete user
@router.delete("/{user_id}", dependencies=[Depends(helpers.dependency.JWTBearer())])
def delete_user_by_id(user_id:str, request: Request):
    user = get_user_info(request)
    # Allow access
    has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user)

    # connect to the database
    db_collection = get_db_collection(DBCollections.USERS_COLLECTION, create_if_null = True)

    query = {"_id": user_id}
    # Find the document that matches the query
    db_collection.delete_one(query)

    return Response(status_code=204)


# Create Update Profile
@router.post("/permission/{user_id}", response_model=UserResponseWithId, dependencies=[Depends(helpers.dependency.JWTBearer())])
def set_user_permissions(user_id:str, permission: Permission, request: Request):
    # change to put request at some point
    user = get_user_info(request)

    if permission.groupId == Defaults.DEFAULT_GROUP_ID:
        # System Admin and Group Admin Users can update
        has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user)
    else:
        # System Admin and Group Admin Users can update
        system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
        group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = permission.groupId, user = user, throw_exception=False)

        if not (system_admin or group_admin):
            raise UNAUTHORIZED_EXCEPTION
    
    # For now only allow AllowedAccessTypes.ALLOWED
    if not (permission.access in AllowedAccessTypes.ALLOWED):
        raise DATA_FORMAT_EXCEPTION
    
    # connect to the groups database
    db_collection_groups = get_db_collection(DBCollections.GROUP_COLLECTION)
    query_result_group = db_collection_groups.find_one({"_id": permission.groupId})
    # does group exist?
    if permission.groupId != Defaults.DEFAULT_GROUP_ID and query_result_group == None:
        raise NOT_FOUND_EXCEPTION
        
    # connect to the database
    db_collection = get_db_collection(DBCollections.USERS_COLLECTION)

    # Find the document that matches the query : does user exist?
    query_result = db_collection.find_one({"_id": user_id})
    if query_result == None:
        raise NOT_FOUND_EXCEPTION
        

    permissions_db_list = []
    new_permission = True
    for permission_db in query_result["permissions"]:
        if permission_db["groupId"] == permission.groupId:
            if not (permission.groupId != Defaults.DEFAULT_GROUP_ID and permission.access == AccessTypes.VIEWER):
                permissions_db_list.append(permission.model_dump())
            new_permission = False
        else:
            permissions_db_list.append(permission_db)

    if new_permission:
        if not (permission.groupId != Defaults.DEFAULT_GROUP_ID and permission.access == AccessTypes.VIEWER):
            permissions_db_list.append(permission.model_dump())

        
    

    print(permissions_db_list)
    db_collection.update_one({"_id": user_id}, {"$set": {"permissions": permissions_db_list}})
    # db_collection.replace_one(query, query_result)

    # Find the document that matches the query
    user_query_result = db_collection.find_one({"_id": user_id})
    user_query_result["id"] = user_id
    del user_query_result["_id"] 
    del user_query_result["security"] 

    return UserResponseWithId(** user_query_result)


# Create Update Profile
@router.post("/edit_my/{type}", dependencies=[Depends(helpers.dependency.JWTBearer())])
def edit_user_info(type:SetType, params: EditUserRequest, request: Request):
    # change to put request at some point
    user = get_user_info(request)

    # System Admin and Group Admin Users can Create Device
    has_access(access_types = [AccessTypes.ADMIN, AccessTypes.VIEWER], groupId = Defaults.DEFAULT_GROUP_ID,user = user)

    # connect to the database
    db_collection = get_db_collection(DBCollections.USERS_COLLECTION)

    if type == SetType.username:

        # Find the document that matches the query : does user exist?
        db_collection.update_one({"_id": user.id}, {"$set": {"name": params.value}})

    elif type == SetType.password:
        password = params.value.encode('utf-8')    # Convert password to bytes
        salt = bcrypt.gensalt()  # Generate a random salt
        security = {
            "hash": bcrypt.hashpw(password, salt),
            "salt": salt,
        }
        
        # Not recommend to store user info and passwords together. (this is a personal project)
        db_collection.update_one({"_id": user.id}, {"$set": {"security": security}})


    # Find the document that matches the query
    user_query_result = db_collection.find_one({"_id": user.id})
    user_query_result["id"] = user.id
    del user_query_result["_id"] 
    del user_query_result["security"] 

    return UserResponseWithId(** user_query_result)


