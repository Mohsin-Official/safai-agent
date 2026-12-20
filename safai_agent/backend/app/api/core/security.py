
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.api.core.config import settings
from app.api.core.supabase import supabase


security = HTTPBearer(auto_error=False)


async def get_current_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    # Check whether a token was provided
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required."
        )

    try:
        # Verify the access token with Supabase Auth
        response = supabase.auth.get_user(credentials.credentials)
        user = response.user

        if user is None:
            raise Exception("Invalid user token.")

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token."
        )

    # Check whether the authenticated user is the configured admin
    user_email = (user.email or "").strip().lower()
    admin_email = settings.ADMIN_EMAIL.strip().lower()

    if user_email != admin_email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required."
        )

    return user
