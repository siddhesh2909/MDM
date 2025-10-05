# Pydantic models
from enum import Enum
from pydantic import BaseModel, Field
# from organisation_models import *


class Role(BaseModel):
    name: str

class OrgRole(BaseModel):
    name: str = "Owner"

class Organization(BaseModel):
    name: str
    orgRoles: OrgRole

class User(BaseModel):
    userName: str
    firstName: str
    lastName: str
    email: str

class Permission(BaseModel):
    groupId: str
    access: str

class UserCreateRequest(BaseModel):
    userName: str
    firstName: str
    lastName: str
    email: str
    password: str
    accountType: str
    organisation: list[Organization]

class UserCreate(UserCreateRequest):
    permissions: list[Permission]

class UserResponse(BaseModel):
    userNname: str
    email: str
    permissions: list[Permission]
    organisation: list[Organization]

class UserInResponse(User):
    id: str

class UserResponseWithId(UserResponse):
    id: str = Field(description="days of data", default="")

class EditUserRequest(BaseModel):
    value: str

class SetType(Enum):
    """Type Enum"""
    password = "password"
    username = "username"