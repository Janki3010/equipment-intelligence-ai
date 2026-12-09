from fastapi import Depends, APIRouter, HTTPException
from fastapi_restful.cbv import cbv
from fastapi import BackgroundTasks
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_201_CREATED, HTTP_200_OK
from datetime import datetime

from app.core.config import settings
from app.services.refresh_token_service import RefreshTokenService
from app.utils.token import decode_token, create_access_token

from app.schemas.authentication import (
    UserCreate,
    Login,
    TokenResponse,
    ForgotPasswordRequest,
    ResetPassword
)

from app.services.authentication_service import AuthenticationService

auth_router = APIRouter(prefix="/auth", tags=["Authentication"])

@cbv(auth_router)
class AuthenticationController:
    def __init__(self, auth_service: AuthenticationService = Depends()):
        self.auth_service = auth_service
        self.refresh_token_service = RefreshTokenService()

    @auth_router.post("/register", status_code=HTTP_201_CREATED, summary="Register a new user")
    def register(
            self,
            background_tasks: BackgroundTasks,
            user: UserCreate,
    ):
        self.auth_service.register(user, background_tasks)
        return {"message": "User created! Please check your email to verify your account."}

    @auth_router.post("/login", response_model=TokenResponse, status_code=HTTP_200_OK, summary="Login user")
    def login(
        self,
        user: Login,
    ):
        user_name, access_token, refresh_token = self.auth_service.login(user)
        return {"user_name": user_name, "access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

    @auth_router.get("/verify-email/{token}", summary="Verify email with token", include_in_schema=False)
    def verify_email(self, token: str):
        self.auth_service.verify_email(token)
        return RedirectResponse(url=f"{settings.FRONTEND_URL}/login", status_code=303)

    @auth_router.post("/forgot-password", summary="Request password reset")
    def forgot_password(
        self,
        background_tasks: BackgroundTasks,
        request: ForgotPasswordRequest
    ):
        self.auth_service.forgot_password(request, background_tasks)
        return {"message": "Password reset email sent."}

    @auth_router.post("/reset-password/{token}", summary="Reset password")
    def reset_password(
        self,
        token: str,
        request: ResetPassword
    ):
         self.auth_service.reset_password(token, request)
         return {"message": "Password reset successfully"}

    @auth_router.post("/admin/login", response_model=TokenResponse, status_code=HTTP_200_OK, summary="Login user")
    def admin_login(
            self,
            user: Login
    ):
        access_token = self.auth_service.admin_login(user)
        return {"access_token": access_token, "token_type": "bearer"}

    @auth_router.post("/access_token/generate")
    def refresh_token(self, refresh_token: str):
        token_data = decode_token(refresh_token)

        if not token_data:
            db_token = self.refresh_token_service.get_refresh_token(refresh_token)
            if db_token.expires_at < datetime.utcnow():
                self.refresh_token_service.delete_refresh_tokens(db_token.id)
            raise HTTPException(status_code=401, detail="Invalid or expired refresh token")

        user_id = str(token_data["user_id"])
        email = token_data["email"]

        new_access_token = create_access_token(user_id, email)

        return {"access_token": new_access_token, "token_type": "bearer"}