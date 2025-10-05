import asyncio
from dataclasses import Field

from helpers.rabbitmq_factory import *

from models.api_models import ApiResponse

from models.device_models import CommandType, Device, DeviceCommand, ProvisionSecrete

from helpers.exceptions import NOT_FOUND_EXCEPTION, UNAUTHORIZED_EXCEPTION
from helpers import permissions

from helpers.validations import *

from helpers.permissions import has_access

from helpers.data_factory import delete_device, get_db, get_db_collection, get_devices_by_group

from helpers.user_helper import get_user_info

from models.group_models import IoTGroup

from fastapi import APIRouter, Path, Query, Request
from fastapi.responses import JSONResponse
from fastapi import Depends
from pydantic import BaseModel
import pymongo
import bcrypt
import uuid
import helpers.dependency
from app_constants import *


router = APIRouter(
    prefix="/api/v1/commands",
    tags=["Device Commands Controller"]
)


# Send device command
@router.post("/command/{device_id}/{command_type}", dependencies=[Depends(helpers.dependency.JWTBearer())])
async def send_command_to_device(device_id:str,
                                 device_command: DeviceCommand,
                                 request: Request,
                                 command_type: CommandType = Path(..., description="Commands", example=CommandType.COMMAND)):
    user = get_user_info(request)

    # connect to the database
    db_collection = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)

    # Find the document that matches the query
    query_result_device = db_collection.find_one({"_id": device_id})
    if query_result_device is None:
        raise NOT_FOUND_EXCEPTION
    
    query_result_device["id"] = query_result_device["_id"]
    del query_result_device["_id"]
    device = Device(**query_result_device)

    # System Admin and Group Admin Users can Create Device
    system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
    group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = device.group_id, user = user, throw_exception=False)

    if not (system_admin or group_admin):
        raise UNAUTHORIZED_EXCEPTION

    try:
        # send command
        command_response = send_device_command(device, command_type.value,device_command)
        return JSONResponse(content={"status": command_response.status, "message": command_response.message}, status_code=command_response.status_code)
    except asyncio.TimeoutError:
        print("Function timed out after 20 seconds")
        return JSONResponse(content={"status": "ack-timeout", "detail": "device might be offline"}, status_code=404)  # Call another function after a timeout
    except Exception as e:
        # handle any other exceptions
        return JSONResponse(content={"status": "error", "detail": "an unknown error occured, device might be offline"}, status_code=404)