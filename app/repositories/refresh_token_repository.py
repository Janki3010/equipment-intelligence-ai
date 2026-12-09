from datetime import datetime, timedelta

from app.core.config import settings
from app.repositories.base_repository import BaseRepository
from app.models.authentication import RefreshToken

class RefreshTokenRepository(BaseRepository):
    def __init__(self):
        super().__init__(RefreshToken)
        self.REFRESH_TOKEN_EXPIRE_TIME = settings.REFRESH_TOKEN_EXPIRE_TIME

    def save_token(self, user_id: str, token: str):
        expires_at = datetime.utcnow() + timedelta(days=self.REFRESH_TOKEN_EXPIRE_TIME)
        db_token = RefreshToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at,
            created_at=datetime.utcnow(),
        )
        return self.save(db_token)

    def delete_existing_refresh_tokens(self, id: str):
        self.delete_by_id(id)

    def get_token(self, token: str):
        return self.get_by_filters(
            {"token": token},
        )