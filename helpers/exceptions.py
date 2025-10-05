from fastapi import HTTPException


CREDENTIAL_EXCEPTION = HTTPException(
    status_code = 403,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"}
)

UUID_EXCEPTION = HTTPException(
    status_code = 400,
    detail="ID format error. UUID format required",
    headers={"WWW-Authenticate": "Bearer"}
)

UNAUTHORIZED_EXCEPTION = HTTPException(
    status_code = 401,
    detail="Unauthorized access",
    headers={"WWW-Authenticate": "Bearer"}
)

DATA_FORMAT_EXCEPTION = HTTPException(
    status_code = 400,
    detail="data format exception",
    headers={"WWW-Authenticate": "Bearer"}
)

DATA_ID_FORMAT_EXCEPTION = HTTPException(
    status_code = 400,
    detail="id already exist.",
    headers={"WWW-Authenticate": "Bearer"}
)

NOT_FOUND_EXCEPTION = HTTPException(
    status_code = 404,
    detail="data not found",
    headers={"WWW-Authenticate": "Bearer"}
)

BROKER_CONNECTION_EXCEPTION = HTTPException(
    status_code = 404,
    detail="broker connection error",
    headers={"WWW-Authenticate": "Bearer"}
)

UNKNOWN_EXCEPTION = HTTPException(
    status_code = 404,
    detail="unknown error occured",
    headers={"WWW-Authenticate": "Bearer"}
)

class WsSendError(Exception):
    def __init__(self, user):
        super().__init__(f"websocket send error occured")