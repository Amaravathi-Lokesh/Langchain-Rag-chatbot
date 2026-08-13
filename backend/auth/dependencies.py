from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from database.client import supabase


security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    access_token = credentials.credentials

    try:

        response = supabase.auth.get_user(
            access_token
        )

        user = response.user

        if user is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

        return user

    except Exception as exc:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token"
        ) from exc