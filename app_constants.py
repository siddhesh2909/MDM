import os
from dotenv import load_dotenv

'''
Copy Important variables into an environment variable file.
'''
load_dotenv()

class API:
    PORT = int(os.environ.get("PORT", 7000))


class SystemLoginAccess:
    USER_NAME = os.environ.get("RABBIT_MQ_USER_NAME")
    PASSWORD = os.environ.get("RABBIT_MQ_PASSWORD")

class RabbitMqConnectionParams:
    HOST = os.environ.get("RABBIT_MQ_HOST")
    PORT = int(os.environ.get("RABBIT_MQ_PORT",15672))
    API_URL_HOST = "http://" + str(HOST)

class DefaultAdminUser:
    NAME = "admin"
    FIRST_NAME = "admin"
    LAST_NAME = "admin"
    ACCOUNT_TYPE = "personal"
    EMAIL = os.environ.get("ADMIN_USER_EMAIL")
    PASSWORD = os.environ.get("ADMIN_USER_PASSWORD")
    DEFAULT_ORGANISATION = "DEFAULT"
    DEFAULT_ORGANISATION_ROLE = "OWNER"

class DefaultRouterUser:
    NAME = "device_router"
    EMAIL = "device@device.com"
    PASSWORD = "device"
    DEFAULT_ORGANISATION = "DEFAULT"


class Keys:
    API_KEY = os.environ.get("API_KEY")
    ROUTER_KEY_BASE = "device_router:"
    WS_API_KEY = os.environ.get("WS_API_KEY")


class DBConnectionParams:
    # MongoDB host address
    DB_HOST = os.environ.get("DB_HOST")
    DB_PORT = int(os.environ.get("DB_PORT",27017))
    DB_Name = os.environ.get("DB_Name")
    DB_USER = os.environ.get("DB_USER_NAME")
    DB_PASSWORD = os.environ.get("DB_PASSWORD")




class TokenParams:
    ACCESS_TOKEN_EXPIRE_HOURS = 5   # 3 hours
    REFRESH_TOKEN_EXPIRE_HOURS = 730  # 1 month
    SECRETE_KEY = "IoT Master Class"
    ALGORITHM = "HS256"


class DBCollections:
    USERS_COLLECTION = "users"
    ORGANISATION_COLLECTION = "organisations"
    GROUP_COLLECTION = "groups"
    DEVICE_COLLECTION = "devices"
    PROVISION_COLLECTION = "provisioned_devices"
    PROFILE_COLLECTION = "profiles"
    TELEMETRY_COLLECTION = "telemetry_series_db"


class OrgAccessTypes:
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    MEMBER = "MEMBER"
    VIEWER = "VIEWER"

class AccessTypes:
    ADMIN = "ADMIN"
    VIEWER = "VIEWER"
    ANALYST = "ANALYST"
    DEVICE_ROUTER = "DEVICE_ROUTER"

class AllowedAccessTypes:
    ALLOWED = [AccessTypes.ADMIN, AccessTypes.VIEWER, AccessTypes.ANALYST]

class StateName:
    STATE = "STATE"
    BRIGHTNESS = "BRIGHTNESS"
    TEMPERATURE = "TEMPERATURE"
    HUMIDITY = "HUMIDITY"
    SENSOR = "SENSOR"
    PING = "PING"
    SPEED = "SPEED"

class Defaults:
    DEFAULT_GROUP_ID = "0"
    DEFAULT_ORGANISATION_ID = "0"
    DEFAULT = "DEFAULT"
    PING = "PING"
    DEFAULT_STATE_PROFILE_ID = "9bb0579f-13e8-487f-84a4-b737742f89e3"
    DEFAULT_SENSOR_PROFILE_ID = "e28329f7-c670-4d6d-83ce-34bd66203017"
    DEFAULT_LED_PROFILE_ID = "1e9140e9-1658-4b10-a669-8206f16a880f"
    DEFAULT_HUMIDITY_PROFILE_ID = "1bb98b3c-e7de-4aa9-bd1b-8918fbca45b5"
    DEFAULT_TEMPERATURE_PROFILE_ID = "7c54d2b4-b729-429b-abf3-643399fe639b"
    DEFAULT_LAMP_PROFILE_ID = "4fb7d5f9-ad83-4038-ac56-ab0b396b8808"
    DEFAULT_MOTOR_PROFILE_ID = "3c069280-7848-42a2-8de9-f0773e472c18"

class DefaultProfileName:
    SENSOR = "SENSOR"
    LED = "LED"
    LAMP = "LAMP"
    HUMIDITY = "HUMIDITY"
    TEMPERATURE = "TEMPERATURE"
    MOTOR = "MOTOR"


class ChannelTypes:
    COMMAND = "COMMAND"

class UserTypes:
    PERSONAL = "PERSONAL"
    ORGANIZATION = "ORGANIZATION"


class SenderTypes:
    SERVER = "WS_SERVER"
    DEVICE_ROUTER = "DEVICE_ROUTER"
