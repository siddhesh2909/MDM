
from helpers.exceptions import CREDENTIAL_EXCEPTION
from app_constants import Defaults

from models.user_models import UserCreate, UserResponseWithId
from models.organisation_models import OrganisationCreate, OrganisationResponseWithId
from helpers.user_helper import get_user_info
from fastapi import HTTPException, Request

def has_access(access_types: list[str], groupId: str, user: UserResponseWithId, throw_exception = True):
    for access_type in access_types:
        for permission in user.permissions:
            if permission.access == access_type and permission.groupId == groupId:
                return True
    
    if throw_exception == True:
        raise CREDENTIAL_EXCEPTION
    else:
        return False
    
def has_organisation_access(access_types: list[str], organisationId: str, organisation: OrganisationResponseWithId, throw_exception = True):
    for access_type in access_types:
        for permission in organisation.permissions:
            if permission.access == access_type and permission.organisationId == organisationId:
                return True

    if throw_exception == True:
        raise CREDENTIAL_EXCEPTION
    else:
        return False