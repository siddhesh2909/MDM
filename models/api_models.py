from typing import Any
from pydantic import BaseModel


class ApiResponse(BaseModel):
    """ApiResponse Object"""
    status: str
    status_code: int
    message: Any