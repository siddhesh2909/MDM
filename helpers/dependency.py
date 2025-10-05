from helpers.exceptions import CREDENTIAL_EXCEPTION
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, OAuth2PasswordBearer
from app_constants import *
import jwt
import pymongo



class JWTBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super(JWTBearer, self).__init__(auto_error=auto_error)

    async def __call__(self, request: Request):

        credentials: HTTPAuthorizationCredentials = await super(JWTBearer, self).__call__(request)
        if credentials:
            if not credentials.scheme == "Bearer":
                raise CREDENTIAL_EXCEPTION
            if not self.verify_jwt(credentials.credentials):
                raise CREDENTIAL_EXCEPTION
            return credentials.credentials
        else:
            raise CREDENTIAL_EXCEPTION

    def verify_jwt(self, token: str) -> bool:
        isTokenValid: bool = False

        try:
            payload = jwt.decode(token, TokenParams.SECRETE_KEY, algorithms=[TokenParams.ALGORITHM])
        except:
            payload = None
            
        if payload:
            isTokenValid = True
        return isTokenValid