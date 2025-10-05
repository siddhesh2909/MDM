
import uuid
from helpers.exceptions import DATA_FORMAT_EXCEPTION, UUID_EXCEPTION

from fastapi import HTTPException


def should_have_valid_uuid(uuid_string : str):
    try:
        # Attempt to parse the string as a UUID
        uuid_obj = uuid.UUID(uuid_string)
    except ValueError:
        raise UUID_EXCEPTION
    
def validate_accepted_values(value: str, accepted_values : list[str], message=None):
    for accepted in accepted_values:
        if value == accepted:
            return True
        
    if not message is None:
        exception = DATA_FORMAT_EXCEPTION
        exception.detail = message
    
    raise exception