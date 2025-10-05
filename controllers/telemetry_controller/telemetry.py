import asyncio
from dataclasses import Field

from helpers.rabbitmq_factory import *

from models.api_models import ApiResponse

from models.device_models import CommandType, Device, TelemetryRequest, TimeFrequencyType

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
    prefix="/api/v1/telemetry",
    tags=["Telemetry Controller"]
)


# Request for telemetry.
@router.post("/", response_model=[], dependencies=[Depends(helpers.dependency.JWTBearer())])
async def retreive_telemetry_for(request: Request,
                                 params: TelemetryRequest):
    user = get_user_info(request)

    # Has access
    has_access(access_types=[AccessTypes.ADMIN, AccessTypes.VIEWER],
               groupId=Defaults.DEFAULT_GROUP_ID, user=user)

    # connect to the database
    db_collection = get_db_collection(
        DBCollections.TELEMETRY_COLLECTION, create_if_null=True)

    # Calculate the start time (from the current time)
    server_time = datetime.utcnow()  # + timedelta(hours=-5)
    start_time = server_time - timedelta(hours=3)

    if params.time_interval.frequency == TimeFrequencyType.MINUTES:
        start_time = server_time - \
            timedelta(minutes=params.time_interval.value)
    elif params.time_interval.frequency == TimeFrequencyType.HOUR:
        start_time = server_time - timedelta(hours=params.time_interval.value)
    elif params.time_interval.frequency == TimeFrequencyType.DAY:
        start_time = server_time - timedelta(days=params.time_interval.value)

    # Define your query to filter data within the time range
    # query = {'timestamp': {'$gte': start_time}}
    query = {
        'timestamp': {'$gte': start_time},
        'tags.device_id': {'$in': params.device_ids},
        'tags.name': {'$in': params.profile_states}
    }

    # Execute the query
    query_result = db_collection.find(query)
    api_response = []
    # {"timestamp":"2023-11-12T09:23:51.000Z","value":59,"device_id":"bd6546d8-bc53-4ca8-85d1-9169b2fe6ecd","name":"SENSOR","device_type":"THERMOMETER"}

    for document in query_result:
        time_stamp = document['timestamp']
        if str(time_stamp) >= str(start_time):
            new_york_offset_standard = timedelta(hours=-5)
            current_time = document["timestamp"] + new_york_offset_standard
            api_response.append({
                "value": document["value"],
                "timestamp": current_time,
                "device_id": document["tags"]["device_id"],
                "name": document["tags"]["name"],
                "device_type": document["tags"]["device_type"]
            })

    return api_response
