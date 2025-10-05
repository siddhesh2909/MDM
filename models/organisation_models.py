# Pydantic models
from enum import Enum
from pydantic import BaseModel, Field


class OrgRole(BaseModel):
    name: str = "Owner"

class Organization(BaseModel):
    name: str
    roles: list[OrgRole]

class Organisation(BaseModel):
    name: str
    email: str

class Permission(BaseModel):
    organisationId: str
    access: str

class OrganisationCreateRequest(BaseModel):
    name: str
    email: str
    password: str

class OrganisationCreate(OrganisationCreateRequest):
    permissions: list[Permission]

class OrganisationResponse(BaseModel):
    name: str
    email: str
    permissions: list[Permission]

class OrganisationInResponse(Organisation):
    id: str

class OrganisationResponseWithId(OrganisationResponse):
    id: str = Field(description="days of data", default="")

class EditOrganiationRequest(BaseModel):
    value: str

class EditOrganisationRequest(BaseModel):
    value: str

class SetType(Enum):
    """Type Enum"""
    password = "password"
    username = "username"
    organisationName = "organisationName"