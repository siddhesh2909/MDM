from dataclasses import Field
import json

from helpers.rabbitmq_factory import create_rabbitmq_user, delete_device_from_rabbitmq_user, delete_rabbitmq_user, permit_rabbitmq_user

from models.device_models import ConnectionString, Device, DeviceEditRequest, DeviceProfileMap, DeviceRequest, ProvisionData, ProvisionSecrete, SetDevicesRequest

from helpers.exceptions import DATA_ID_FORMAT_EXCEPTION, NOT_FOUND_EXCEPTION, UNAUTHORIZED_EXCEPTION
from helpers import permissions

from helpers.validations import *

from helpers.permissions import has_access

from helpers.data_factory import delete_device, get_db, get_db_collection, get_devices_by_group, register_device_to_db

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
    prefix="/api/v1/devices",
    tags=["Device Controller"]
)

# # Get profile
@router.get("/{device_id}/profile", response_model=DeviceProfileMap, dependencies=[Depends(helpers.dependency.JWTBearer())])
def get_device_profile_map(device_id:str, request: Request):
    user = get_user_info(request)

    # connect to the database
    db_collection = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)

    # Find the document that matches the query
    query_result_device = db_collection.find_one({"_id": device_id})
    if query_result_device is None:
        raise NOT_FOUND_EXCEPTION
    
    # System Admin and Group Admin Users can Create Device
    system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
    group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = query_result_device["group_id"], user = user, throw_exception=False)

    if not (system_admin or group_admin):
        raise UNAUTHORIZED_EXCEPTION
    
    # connect to the database
    db_collection_profiles = get_db_collection(DBCollections.PROFILE_COLLECTION, create_if_null = True)

    # Find the document that matches the query
    query_result_profile = db_collection_profiles.find_one({"name": query_result_device["profile_name"]})

    if query_result_profile is None:
        raise NOT_FOUND_EXCEPTION

    return DeviceProfileMap(**query_result_profile, id=str(query_result_profile.pop("_id")))


# Get devices by group
@router.get("/group/{group_id}", response_model=list[Device], dependencies=[Depends(helpers.dependency.JWTBearer())])
def get_devices_by_group_id(group_id:str, request: Request):
    user = get_user_info(request)

    # System Admin and Group Admin Users can Create Device
    system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
    group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = group_id, user = user, throw_exception=False)

    if not (system_admin or group_admin):
        raise UNAUTHORIZED_EXCEPTION

    # connect to the database
    query_result = get_devices_by_group(group_id)

    if query_result is None:
        raise NOT_FOUND_EXCEPTION
    
    return [Device(**document, id=str(document.pop("_id"))) for document in query_result] 


# Get devices by group
@router.get("/group/{group_id}/include_sub_groups", response_model=dict[str, list[Device]], dependencies=[Depends(helpers.dependency.JWTBearer())])
def get_devices_by_group_id(group_id:str, request: Request):
    user = get_user_info(request)

    # System Admin and Group Admin Users can Create Device
    system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
    group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = group_id, user = user, throw_exception=False)

    if not (system_admin or group_admin):
        raise UNAUTHORIZED_EXCEPTION
    
    # connect to the database
    query_result_groups = get_all_groups_plus_sub_groups(group_id)

    if query_result_groups is None:
        raise NOT_FOUND_EXCEPTION
    
    group_map = {}
    ids_to_find = []

    for obj in query_result_groups:
        group_map[obj["_id"]] = []
        ids_to_find.append(obj["_id"])
    
    query_result_devices = find_all_devices_in_groups(ids_to_find)

    for device in query_result_devices:
        result = Device(**device, id=str(device.pop("_id")))
        group_map[device["group_id"]].append(result)

    return group_map

def find_all_devices_in_groups(ids_to_find):
    query_devices = {"group_id": {"$in": ids_to_find}}
    db_collection = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)
    # Find the document that matches the query
    query_result = db_collection.find(query_devices)
    return query_result

def get_all_groups_plus_sub_groups(group_id):
    db_collection = get_db_collection(DBCollections.GROUP_COLLECTION, create_if_null = True)

    # Find all documents
    # Define the query
    query = {"$or": [{"_id": group_id}, {"primaryId": group_id}]}
    query_result = db_collection.find(query)
    return query_result


# Create device
@router.post("/group/{group_id}", response_model=Device, dependencies=[Depends(helpers.dependency.JWTBearer())])
def create_device_for_group(group_id:str, device: DeviceRequest, request: Request):
    device_dict = device.model_dump()
    user = get_user_info(request)

    # System Admin and Group Admin Users can Create Device
    system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
    group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = group_id, user = user, throw_exception=False)

    if not (system_admin or group_admin):
        raise UNAUTHORIZED_EXCEPTION
    
    # connect to the database
    db_collection = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)
    
    if device.parent_id != Defaults.DEFAULT_GROUP_ID:
        # Find the document that matches the query
        query_result_device = db_collection.find_one({"_id": device.parent_id})
        if query_result_device is None:
            exception_device = NOT_FOUND_EXCEPTION
            exception_device.detail = "parent device not found"
            raise exception_device

    device_dict["group_id"] = group_id
    device_dict["_id"] = str(uuid.uuid4())
    insert_result = db_collection.insert_one(device_dict)
    insert_id = str(insert_result.inserted_id)
    del device_dict["_id"]

    return {**device_dict, "id": insert_id}

# Edit device
@router.post("/{device_id}", response_model=Device, dependencies=[Depends(helpers.dependency.JWTBearer())])
def edit_device(device_id:str, device: DeviceEditRequest, request: Request):
    user = get_user_info(request)

    # System Admin and Group Admin Users can Create Device
    system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
    group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = device.group_id, user = user, throw_exception=False)

    if not (system_admin or group_admin):
        raise UNAUTHORIZED_EXCEPTION

    # connect to the database
    db_collection = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)
    device_dict = device.model_dump()
    device_update = Device(**device_dict, id=device_id)
    device_update_dict = device_update.model_dump()
    del device_update_dict["id"]
    device_update_dict["_id"] = device_id

    db_collection.replace_one({"_id": device_id}, device_update_dict)

    return {**device_dict, "id": device_id}


# Delete device
@router.delete("/{device_id}", dependencies=[Depends(helpers.dependency.JWTBearer())])
def delete_device_by_id(device_id:str, request: Request):
    user = get_user_info(request)

    # get the device and its group id
    # connect to the database
    db_collection = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)

    # Find the document that matches the query
    query_result_device = db_collection.find_one({"_id": device_id})
    if query_result_device is None:
        raise NOT_FOUND_EXCEPTION
    
    # System Admin and Group Admin Users can Modify a Permissions
    system_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = Defaults.DEFAULT_GROUP_ID,user = user, throw_exception=False)
    group_admin = has_access(access_types = [AccessTypes.ADMIN], groupId = query_result_device["group_id"],user = user, throw_exception=False)

    if not (system_admin or group_admin):
        raise UNAUTHORIZED_EXCEPTION
    
    # Find dependent document that matches the query
    query_result_sub_device = db_collection.find({"parent_id": device_id})
    if query_result_sub_device is not None and len(list(query_result_sub_device)) > 0:
        exception =  DATA_FORMAT_EXCEPTION
        exception.detail = "one or more devices are linked to this device"
        raise exception

    
    # delete from rabbitmq
    try:
        delete_device_from_rabbitmq_user(device_id)
    except:
        pass

    # delete from database
    delete_device(device_id)


    return Response(status_code=204)


# Provision a device
@router.post("/provision/{device_id}/{api_key}", response_model=ConnectionString)
def provision_device_with_id(device_id:str, api_key: str, secrete: ProvisionSecrete):
    if api_key != Keys.API_KEY:
        raise UNAUTHORIZED_EXCEPTION
        
    # connect to the database
    db_collection = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)

    # Find the document that matches the query
    query_result_device = db_collection.find_one({"_id": device_id})
    if query_result_device is None:
        raise NOT_FOUND_EXCEPTION


    # create_rabbitmq_user(device_id, secrete.secrete_key)
    delete_rabbitmq_user(device_id)
    create_rabbitmq_user(device_id, secrete.secrete_key)
    permit_rabbitmq_user(device_id)
    connection_string = register_device_to_db(device_id=device_id, secrete=secrete)
    
    return {"connection_string":connection_string}


# Provision a device
@router.post("/provision/group/{group_id}/{api_key}", response_model=ConnectionString)
def register_and_provision_device_to_group(group_id:str, api_key: str, devices: SetDevicesRequest):
    if api_key != Keys.API_KEY:
        raise UNAUTHORIZED_EXCEPTION
    
    # connect to the database
    db_collection_group = get_db_collection(DBCollections.GROUP_COLLECTION)

    # Find the document that matches the query
    query_result_group = db_collection_group.find_one({"_id": group_id})

    if query_result_group is None:
        exeption = DATA_ID_FORMAT_EXCEPTION
        exeption.detail = "group does not exist"
        raise exeption
        
    # connect to the database
    db_collection_device = get_db_collection(DBCollections.DEVICE_COLLECTION)

    # Does parent device already exist
    query_result_device = db_collection_device.find_one({"_id": devices.parent_device.id})
    
    if devices.parent_device.is_new and query_result_device is not None:
        # exeption = DATA_ID_FORMAT_EXCEPTION
        # exeption.detail = "new parent_device already exists"
        # raise exeption
        pass
    
    ids_to_find = []
    all_devices = []
    for secondary_device in devices.sub_devices:
        if secondary_device.is_new:
            ids_to_find.append(secondary_device.id)
        # process for storage
        secondary_device.parent_id = devices.parent_device.id
        s_device = secondary_device.model_dump()
        del s_device["is_new"]
        del s_device["id"]
        s_device["_id"] = secondary_device.id
        s_device["group_id"] = group_id
        all_devices.append(s_device)

    # Use the find method with the _id values in the query
    # result = db_collection_device.find({'_id': {'$in': ids_to_find}})
    count = db_collection_device.count_documents({'_id': {'$in': ids_to_find}})
    # does child already exist?
    if count > 0:
        # exeption = DATA_ID_FORMAT_EXCEPTION
        # exeption.detail = "some new sub devices exist"
        # raise exeption
        pass

    # process data to be updated.
    devices.parent_device.parent_id = "0"   # reset id to zero.
    p_device = devices.parent_device.model_dump()
    del p_device["is_new"]
    del p_device["id"]
    p_device["_id"] = devices.parent_device.id
    p_device["group_id"] = group_id
    all_devices.append(p_device)
    
    for store_device in all_devices:
        # Specify a filter based on the _id field
        db_collection_device.replace_one({'_id': store_device['_id']}, store_device, upsert=True)

    # create_rabbitmq_user(device_id, secrete.secrete_key)
    delete_rabbitmq_user(devices.parent_device.id)
    create_rabbitmq_user(devices.parent_device.id, devices.secrete_key)
    permit_rabbitmq_user(devices.parent_device.id)
    connection_string = register_device_to_db(device_id=devices.parent_device.id, secrete=ProvisionSecrete(secrete_key=devices.secrete_key))
    
    return {"connection_string":connection_string}



    
