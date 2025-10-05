# Pydantic models
from pydantic import BaseModel, Field


class IoTGroup(BaseModel):
    id: str = Field(description="Group ID", default=None) 
    name: str
    primaryId: str = Field(description="Primary ID", default="0") 
    location: str = Field(description="Location", default="") 
    type: str = Field(description="Type", default="") 
    address: str = Field(description="Address", default="") 