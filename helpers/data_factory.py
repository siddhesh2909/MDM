import uuid
from models.device_models import DeviceProfileMap, ProvisionData, ProvisionSecrete
import pymongo
from app_constants import DBCollections, DBConnectionParams, RabbitMqConnectionParams
from helpers.exceptions import DATA_FORMAT_EXCEPTION, NOT_FOUND_EXCEPTION


def get_db():
    # Create a MongoDB client and connect to the database
    client = pymongo.MongoClient(host=DBConnectionParams.DB_HOST, port=DBConnectionParams.DB_PORT, username=DBConnectionParams.DB_USER, password=DBConnectionParams.DB_PASSWORD)
    db = client[DBConnectionParams.DB_Name]
    return db

def get_db_collection(collection_name: str, create_if_null : bool = True):
    db = get_db()
    
    # Check if the collection exists; if not, create it
    if collection_name not in db.list_collection_names() and create_if_null:
        print("Create Collection : " + collection_name)
        db.create_collection(collection_name)

    return db[collection_name]

def delete_device(device_id: str):
    db_collection = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)

    # Find the document that matches the query
    db_collection.delete_one({"_id": device_id})

def get_devices_by_group(group_id: str):
    db_collection = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)

    query = {"group_id": group_id}
    # Find the document that matches the query
    query_result = db_collection.find(query)
    return query_result

def delete_group(group_id: str):
    # Get Collection
    db_collection = get_db_collection(DBCollections.GROUP_COLLECTION, create_if_null = True)

    # Find dependent document that matches the query
    query_result_sub_group = db_collection.find({"primaryId": group_id})
    if query_result_sub_group is not None and len(list(query_result_sub_group)) > 0:
        exception =  DATA_FORMAT_EXCEPTION
        exception.detail = "one or more groups are linked to this group"
        raise exception

    # Find the document that matches the query
    db_collection.delete_one({"_id": group_id})

    # Get Collection
    db_collection_devices = get_db_collection(DBCollections.DEVICE_COLLECTION, create_if_null = True)

    # Delete the document that matches the query
    db_collection_devices.delete_many({"group_id": group_id})

def get_all_profiles_in_db():
    db_collection = get_db_collection(DBCollections.PROFILE_COLLECTION, create_if_null = True)

    # Find the document that matches the query
    query_result = db_collection.find()
    return query_result

def update_profiles(profile: DeviceProfileMap):
    profile.name = profile.name.upper()
    db_collection = get_db_collection(DBCollections.PROFILE_COLLECTION, create_if_null = True)
    profile_dict = profile.model_dump()


    # does profile with name exist?
    profile_with_name = db_collection.find_one({"name": profile.name})
    if (not (profile_with_name is None)) and profile_with_name["_id"] == profile.id:
        # update profile with id
        profile_dict["_id"] = profile.id
        del profile_dict["id"]
        db_collection.replace_one({"_id": profile.id}, profile_dict)
        del profile_dict["_id"]
        return DeviceProfileMap(**profile_dict, id=profile.id)

    elif not (profile_with_name is None):
        exception_device = NOT_FOUND_EXCEPTION
        exception_device.detail = "Profile with name already exists. Name should be unique"
        raise exception_device

    #if id is not set, create new profile
    if profile.id is None:
        del profile_dict["id"]
        profile_dict["_id"] = str(uuid.uuid4())
        insert_result = db_collection.insert_one(profile_dict)
        del profile_dict["_id"]
        return DeviceProfileMap(**profile_dict, id= str(insert_result.inserted_id))
    else:
        exception_device = NOT_FOUND_EXCEPTION
        exception_device.detail = "Operation cannot be performed. profile_name and Id must be unique"
        raise exception_device


def delete_profile(profile_id: str):
    db_collection = get_db_collection(DBCollections.PROFILE_COLLECTION, create_if_null = True)

    # Delete the document that matches the query
    db_collection.delete_one({"_id": profile_id})

def register_device_to_db(device_id: str, secrete: ProvisionSecrete):
    db_collection = get_db_collection(DBCollections.PROVISION_COLLECTION, create_if_null = True)
    connection_string = device_id  + ":::" + RabbitMqConnectionParams.HOST + ":::" + secrete.secrete_key
    provission_data = ProvisionData(id=device_id, device_id=device_id, connection_string=connection_string)
    provission_data_dict = provission_data.model_dump();
    del provission_data_dict["id"]
    provission_data_dict["_id"] = device_id

    db_data = db_collection.find_one({"device_id": device_id})
    if db_data is None:
        db_collection.insert_one(provission_data_dict)
    else:
        db_collection.replace_one({"device_id": device_id}, provission_data_dict)


    return connection_string


def validate_unique_group_name(group, db_collection, group_id = None):
    group_in_db = db_collection.find_one({"name" : group.name})

    error_exeption = DATA_FORMAT_EXCEPTION
    error_exeption.detail = "group name is not unique"

    if group_id is None:
        if group_in_db is not None:
            raise error_exeption
    else:
        if (group_in_db is not None) and (group_in_db["_id"] != group_id):
            raise error_exeption