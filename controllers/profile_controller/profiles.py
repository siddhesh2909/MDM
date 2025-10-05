from dataclasses import Field

from models.device_models import Device, DeviceEditRequest, DeviceProfileMap, DeviceRequest

from helpers.exceptions import NOT_FOUND_EXCEPTION
from helpers import permissions

from helpers.validations import *

from helpers.permissions import has_access

from helpers.data_factory import *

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
    prefix="/api/v1/profiles",
    tags=["Profile Controller"]
)


# Get all profiles
@router.get("/", response_model=list[DeviceProfileMap], dependencies=[Depends(helpers.dependency.JWTBearer())])
def get_all_profiles(request: Request):
    user = get_user_info(request)

    # System Admin and Group Admin Users can Create Device
    has_access(access_types = [AccessTypes.ADMIN, AccessTypes.VIEWER], groupId = Defaults.DEFAULT_GROUP_ID,user = user)

    # connect to the database
    query_result = get_all_profiles_in_db()

    if query_result is None:
        raise NOT_FOUND_EXCEPTION
    
    return [DeviceProfileMap(**document, id=str(document.pop("_id"))) for document in query_result] 


# Create Update Profile
@router.post("/", response_model=DeviceProfileMap, dependencies=[Depends(helpers.dependency.JWTBearer())])
def create_or_update_profile(profile: DeviceProfileMap, request: Request):
    user = get_user_info(request)

    # System Admin and Group Admin Users can Create Device
    has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user)
    return update_profiles(profile)


# Delete Profile
@router.delete("/{profile_id}", dependencies=[Depends(helpers.dependency.JWTBearer())])
def delete_device_by_id(profile_id:str, request: Request):
    user = get_user_info(request)

    # System Admin and Group Admin Users can Create Device
    has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID, user = user)
    
    # connect to the database
    delete_profile(profile_id)

    return Response(status_code=204)



    
