
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

from supabase import create_client
from app.api.core.config import settings


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# Dedicated client for authentication
auth_client = create_client(
    settings.SUPABASE_URL,
    settings.SUPABASE_ANON_KEY
)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/login")
def admin_login(login_data: LoginRequest):

    # Only the configured admin email can log in
    if login_data.email.lower() != settings.ADMIN_EMAIL.strip().lower():
        raise HTTPException(
            status_code=403,
            detail="Administrator access denied."
        )

    try:
        response = auth_client.auth.sign_in_with_password({
            "email": login_data.email,
            "password": login_data.password
        })

        session = response.session

        if not session:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password."
            )

        return {
            "success": True,
            "message": "Administrator login successful.",
            "access_token": session.access_token,
            "token_type": "bearer",
            "expires_in": session.expires_in
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Admin login error:", error)

        raise HTTPException(
            status_code=401,
            detail="Login failed. Check your credentials."
        )
