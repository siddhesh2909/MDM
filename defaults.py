import uuid

from models.user_models import UserCreate

from models.device_models import *
from helpers.data_factory import get_db, get_db_collection
import pymongo
import bcrypt
from app_constants import DBCollections, DBConnectionParams, DefaultAdminUser, DefaultProfileName, DefaultRouterUser, Defaults, StateName, TokenParams, AccessTypes


# Set application parameters
def set_application_defaults():
    create_default_user(user_info=UserCreate(
        userName = DefaultAdminUser.NAME,
        firstName = DefaultAdminUser.FIRST_NAME,
        lastName = DefaultAdminUser.LAST_NAME,
        email = DefaultAdminUser.EMAIL,
        password = DefaultAdminUser.PASSWORD,
        accountType = DefaultAdminUser.ACCOUNT_TYPE,
        organisation = [
            {
                "name": DefaultAdminUser.DEFAULT_ORGANISATION,
                "orgRoles": { "name": DefaultAdminUser.DEFAULT_ORGANISATION_ROLE }
            }
        ],
        permissions=[
            {
                "groupId": Defaults.DEFAULT_GROUP_ID,
                "access": AccessTypes.ADMIN
            }
        ]
    ))

    create_default_user(user_info=UserCreate(
        userName = DefaultAdminUser.NAME,
        firstName = DefaultAdminUser.FIRST_NAME,
        lastName = DefaultAdminUser.LAST_NAME,
        email = DefaultAdminUser.EMAIL,
        password = DefaultAdminUser.PASSWORD,
        accountType = DefaultAdminUser.ACCOUNT_TYPE,
        organisation = [
            {
                "name": DefaultAdminUser.DEFAULT_ORGANISATION,
                "orgRoles": { "name": DefaultAdminUser.DEFAULT_ORGANISATION_ROLE }
            
            }
        ],
        permissions=[
            {
                "groupId": Defaults.DEFAULT_GROUP_ID,
                "access": AccessTypes.DEVICE_ROUTER
            }
        ]
    ))


    # create general STATE profile
    create_default_device_profile(
        Defaults.DEFAULT, Defaults.DEFAULT_STATE_PROFILE_ID, get_default_profiles)
    
    # create lamp profile
    create_default_device_profile(
        DefaultProfileName.LAMP, Defaults.DEFAULT_LAMP_PROFILE_ID, get_default_led_profiles)
    
    # create led lamp profile
    create_default_device_profile(
        DefaultProfileName.LED, Defaults.DEFAULT_LED_PROFILE_ID, get_default_led_profiles)
    
    # create default sensor profile
    create_default_device_profile(
        DefaultProfileName.SENSOR, Defaults.DEFAULT_SENSOR_PROFILE_ID, get_default_sensor_profiles)
    
    # create humidity sensor profile
    create_default_device_profile(
        DefaultProfileName.HUMIDITY, Defaults.DEFAULT_HUMIDITY_PROFILE_ID, get_default_humidity_profiles)
    
    # create temperature sensor profile
    create_default_device_profile(
        DefaultProfileName.TEMPERATURE, Defaults.DEFAULT_TEMPERATURE_PROFILE_ID, get_default_temperature_profiles)

    # create motor profile
    create_default_device_profile(
        DefaultProfileName.MOTOR, Defaults.DEFAULT_MOTOR_PROFILE_ID, get_default_motor_profiles)


def get_default_profiles():
    return [DeviceProfile(name=StateName.STATE, type="string"),
            DeviceProfile(name=StateName.PING, type="bool")]

def get_default_led_profiles():
    return get_default_profiles() + [DeviceProfile(name=StateName.BRIGHTNESS, type="decimal")]

def get_default_sensor_profiles():
    return [DeviceProfile(name=StateName.SENSOR, type="decimal")]

def get_default_motor_profiles():
    return [DeviceProfile(name=StateName.STATE, type="string"),
            DeviceProfile(name=StateName.SPEED, type="decimal")]

def get_default_humidity_profiles():
    return [DeviceProfile(name=StateName.HUMIDITY, type="decimal")]

def get_default_temperature_profiles():
    return [DeviceProfile(name=StateName.TEMPERATURE, type="decimal")]


# Create Default Profile
def create_default_device_profile(profile_name:str, profile_id:str, get_map_function:callable):
    data = DeviceProfileMap(id=profile_id,
                            name=profile_name,
                            profiles=get_map_function(),
                            view_desc="")

    # connect to the database
    db_collection = get_db_collection(DBCollections.PROFILE_COLLECTION,
                                      create_if_null=True)

    # Find the document that matches the query
    query_result = db_collection.find_one({"name": data.name})
    if query_result:
        return  # already exists

    data_dict = data.model_dump()
    data_dict["_id"] = data.id
    del data_dict["id"]
    db_collection.insert_one(data_dict)

# Create Admin user if not exist


def create_default_user(user_info:UserCreate):
    user_dict = user_info.model_dump()

    # Encrypt password
    password = user_dict["password"].encode('utf-8')  # to bytes
    salt = bcrypt.gensalt()  # Generate a random salt
    security = {
        "hash": bcrypt.hashpw(password, salt),
        "salt": salt,
    }
    user_dict["security"] = security
    del user_dict["password"]

    # connect to the database
    db = get_db()

    # Check if the collection exists; if not, create it
    if DBCollections.USERS_COLLECTION not in db.list_collection_names():
        db.create_collection(DBCollections.USERS_COLLECTION)
    else:
        query = {"email": user_dict["email"]}
        # Find the document that matches the query
        query_result = db[DBCollections.USERS_COLLECTION].find_one(query)
        if query_result:
            return  # User already exists

    # Insert data into the collection
    user_dict["_id"] = str(uuid.uuid4())
    db[DBCollections.USERS_COLLECTION].insert_one(user_dict)
