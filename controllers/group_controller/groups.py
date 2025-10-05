from dataclasses import Field

from helpers.exceptions import NOT_FOUND_EXCEPTION, UNAUTHORIZED_EXCEPTION
from helpers import permissions

from helpers.validations import *

from helpers.permissions import has_access

from helpers.data_factory import delete_device, delete_group, get_db, get_db_collection, validate_unique_group_name

from helpers.user_helper import get_user_info

from models.group_models import IoTGroup

from models.user_models import Permission, UserCreate, UserInResponse, UserResponse
from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse
from fastapi import Depends
from pydantic import BaseModel
import pymongo
import bcrypt
import uuid
import helpers.dependency
from app_constants import *


router = APIRouter(
    prefix="/api/v1/groups",
    tags=["Group Controller"]
)

# Get all group
@router.get("/", response_model=list[IoTGroup], dependencies=[Depends(helpers.dependency.JWTBearer())])
def get_all_groups(request: Request):
    user = get_user_info(request)
    # Allow access to get groups.
    has_access(access_types = [AccessTypes.ADMIN, AccessTypes.VIEWER], groupId = Defaults.DEFAULT_GROUP_ID,user = user)

    # connect to the database
    db_collection = get_db_collection(DBCollections.GROUP_COLLECTION, create_if_null = True)

    # Find all documents
    query_result = db_collection.find()

    return [IoTGroup(**document, id=str(document.pop("_id"))) for document in query_result] 

# Get group
@router.get("/{group_id}", response_model=IoTGroup, dependencies=[Depends(helpers.dependency.JWTBearer())])
def get_group_by_id(group_id:str, request: Request):
    user = get_user_info(request)
    # Allow access to get groups.
    has_access(access_types = [AccessTypes.ADMIN, AccessTypes.VIEWER], groupId = Defaults.DEFAULT_GROUP_ID,user = user)

    # connect to the database
    db_collection = get_db_collection(DBCollections.GROUP_COLLECTION, create_if_null = True)

    query = {"_id": group_id}
    # Find the document that matches the query
    query_result = db_collection.find_one(query)
    if query_result is None:
        raise NOT_FOUND_EXCEPTION
    
    query_result["id"] = str(query_result.pop("_id"))

    return IoTGroup(**query_result)


# Create or update a new group
@router.post("/update", response_model=IoTGroup, dependencies=[Depends(helpers.dependency.JWTBearer())])
def create_update_group(group: IoTGroup, request: Request):
    # group.primaryId = "0"   #Set all groups to be parent of 0 group.
    group_dict = group.model_dump()
    user = get_user_info(request)

    # connect to the database
    db_collection = get_db_collection(DBCollections.GROUP_COLLECTION, create_if_null = True)
    group_id = ""

    if group_dict["id"] is None or len(group_dict["id"].strip()) == 0:
        # Allow only System Admin users to create new groups.
        has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user)

        validate_unique_group_name(group, db_collection, None)

        try:
            del group_dict["id"]
        except KeyError as e:
            print(f"KeyError: {e}")

        group_dict["_id"] = str(uuid.uuid4())
        insert_result = db_collection.insert_one(group_dict)
        group_id = str(insert_result.inserted_id)
        
    else:
        # System Admin and Group Admin Users can Modify a Group
        system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
        group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = group_dict["id"],user = user, throw_exception=False)

        if not (system_admin or group_admin):
            raise UNAUTHORIZED_EXCEPTION
        
        validate_unique_group_name(group, db_collection, group.id)

        # Define the query
        should_have_valid_uuid(group_dict["id"])
        query = {"_id": group_dict["id"]}
        group_id = group_dict["id"]
        del group_dict["id"]

        # Replace/Update the document
        db_collection.replace_one(query, group_dict)

    return {**group.model_dump(), "id": group_id}


# # Add user to group
# @router.post("/user/{user_id}", response_model=UserResponse, dependencies=[Depends(helpers.dependency.JWTBearer())])
# def add_user_to_group(user_id: str, permission: Permission, request: Request):
#     permission_dict = permission.model_dump()
#     user = get_user_info(request)

#     validate_accepted_values(permission.access, accepted_values=[AccessTypes.ADMIN], message="Invalid permission access type")

#     # System Admin and Group Admin Users can Modify a Permissions
#     system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
#     group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = permission.groupId,user = user, throw_exception=False)

#     if not (system_admin or group_admin):
#         raise UNAUTHORIZED_EXCEPTION
    
    
#     # Find the document that matches the query
#     db_collection = get_db_collection(DBCollections.USERS_COLLECTION)
#     query = {"_id": user_id}
#     query_result = db_collection.find_one(query)

#     if query_result is None:
#         raise NOT_FOUND_EXCEPTION

#     permission_index = -1
#     for index, querry_permission in enumerate(query_result["permissions"]):
#         if querry_permission["groupId"] == permission.groupId:
#             permission_index = index

#     if permission_index > -1:
#         query_result["permissions"][permission_index] = permission_dict
#     else:
#         query_result["permissions"].append(permission_dict)
    
#     # Replace/Update the document
#     query = {"_id": user_id}
#     db_collection.replace_one(query, query_result)

#     query_result["id"] = str(query_result.pop("_id"))
#     del query_result["security"]

#     return UserResponse(**query_result)

# Delete user from group
@router.delete("/{group_id}/user/{user_id}", dependencies=[Depends(helpers.dependency.JWTBearer())])
def delete_user_from_group(group_id:str, user_id:str, request: Request):
    user = get_user_info(request)

     # System Admin and Group Admin Users can Modify a Permissions
    system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
    group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = group_id,user = user, throw_exception=False)

    if not (system_admin or group_admin):
        raise UNAUTHORIZED_EXCEPTION
    
    # Find the document that matches the query
    db_collection = get_db_collection(DBCollections.USERS_COLLECTION)
    query = {"_id": user_id}
    query_result = db_collection.find_one(query)

    if query_result is None:
        raise NOT_FOUND_EXCEPTION

    for index, querry_permission in enumerate(query_result["permissions"]):
        if querry_permission["groupId"] == group_id:
            query_result["permissions"].pop(index)

    # Replace/Update the document
    query = {"_id": user_id}
    db_collection.replace_one(query, query_result)

    return Response(status_code=204)


# Delete group
@router.delete("/{group_id}", dependencies=[Depends(helpers.dependency.JWTBearer())])
def delete_group_by_id(group_id:str, request: Request):
    user = get_user_info(request)

     # System Admin and Group Admin Users can Modify a Permissions
    has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user)
    
    # connect to the database
    delete_group(group_id)

    return Response(status_code=204)



    
