# Pydantic models
from datetime import date
from enum import Enum
from app_constants import StateName
from pydantic import BaseModel, Field
from typing import Any, Optional



class DeviceProfile(BaseModel):
    name: str = Field(description="Profile Name")
    type: str = Field(description="Profile Data Type")

class DeviceProfileMap(BaseModel):
    id: str = Field(description="Profile ID", default=None) 
    name: str = Field(description="Device Profile Name: Create a custom profile or use 'DEFAULT'")
    view_desc: str = Field(description="View description", default="") 
    profiles: list[DeviceProfile] = Field(description="Profiles")

class DeviceRequest(BaseModel):
    name: str = Field(description="Unique Device Name")
    type: str = Field(description="Device Type: GATEWAY or DEVICE", default="DEVICE")
    parent_id: str = Field(description="Parent ID: Use '0' for Top Level Device", default="0")
    location: str = Field(description="Device Location", default="")
    zone: str = Field(description="Device Zone", default="")
    profile_name: str = Field(description="Device Profile Name: Create a custom profile or use 'DEFAULT'", default="SENSOR")

class DeviceEditRequest(DeviceRequest):
    group_id: str = Field(description="Group ID")

class ProvisionDeviceRequest(DeviceRequest):
    id: str
    is_new: bool = Field(description="Set if device should be created (true) of updated (false)", default= True)

class Device(DeviceEditRequest):
    id: str

class Command(BaseModel):
    """Command Object"""
    name: str = Field(description="Command Name")
    value: Any = Field(description="Set Value")

class DeviceCommand(BaseModel):
    """Device Object"""
    command_ack: bool = Field(description="Acknoledge response")
    sub_device: bool = Field(description="Send to sub devices")
    commands: list[Command] = Field(description="List of Commands")

class ProvisionSecrete(BaseModel):
    secrete_key: str = Field(description="A secrete only known by the device")

# request for creating and provisioning multiple devices.
class SetDevicesRequest(BaseModel):
    parent_device: ProvisionDeviceRequest  = Field(description="Devices")
    sub_devices: list[ProvisionDeviceRequest] = Field(description="List of secondary devices", default=list[ProvisionDeviceRequest])
    provision_parent: bool = Field(description="Set if device should be provisioned", default= True)
    secrete_key: str = Field(description="A secrete only known by the device")

# Response for provisioning device api (single device)
class ConnectionString(BaseModel):
    connection_string: str = Field(description="IoT Auth Connection Parameters")

class ProvisionData(ConnectionString):
    id: str
    device_id: str = Field(description="device id")

class CommandType(Enum):
    """Command Type Enum"""
    COMMAND = "COMMAND"
    SETTINGS = "SETTINGS"
    FIRMWARE = "FIRMWARE"
    RESET = "RESET"
    REBOOT = "REBOOT"

class TimeFrequencyType(Enum):
    """Enum"""
    MINUTES = "MINUTES"
    HOUR = "HOUR"
    DAY = "DAY"

class TelemetryTimeRequest(BaseModel):
    frequency: TimeFrequencyType = Field(description="days of data", default=TimeFrequencyType.HOUR)
    value: int = Field(description="days of data", default=3)


class TelemetryRequest(BaseModel):
    """Command Object"""
    device_ids: list[str] = Field(description="device ids", default=None)
    time_interval: TelemetryTimeRequest = Field(description="days of data", default = TelemetryTimeRequest(frequency=TimeFrequencyType.HOUR, value=3))
    profile_states: list[str] = Field(description="profile states", default=[StateName.STATE, StateName.BRIGHTNESS, StateName.HUMIDITY, StateName.SENSOR, StateName.TEMPERATURE])



