from datetime import datetime
import uuid
from pydantic import BaseModel, Field
from typing import Any, Optional


class WsResponseData(BaseModel):
    payload: str = Field(description="Payload", default="")
    # status: str = Field(description="Status", default="")

class WsResponse(BaseModel):
    id: str = Field(description="Messagge Id")
    # time: str = Field(description="time message sent")
    channel: str = Field(description="message channel")
    sender: str = Field(description="Who sent this message (sender, server)", default="")
    type: str = Field(description="type of message (subscribed, unsunscribed, telemetry, command)", default="")
    data: WsResponseData = Field(description="Data sent", default=None)

