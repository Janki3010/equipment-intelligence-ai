from app.repositories.refresh_token_repository import RefreshTokenRepository


class RefreshTokenService:
    def __init__(self):
        self.refresh_token_repository = RefreshTokenRepository()

    def get_refresh_token(self, refresh_token: str):
        return self.refresh_token_repository.get_token(refresh_token)

    def delete_refresh_tokens(self, id: str):
        return self.refresh_token_repository.delete_existing_refresh_tokens(id)

    def save_refresh_token(self, user_id, token):
        return self.refresh_token_repository.save_token(user_id, token)