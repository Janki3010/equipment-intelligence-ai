import uuid
from datetime import datetime

from app.models.authentication import User
from app.repositories.base_repository import BaseRepository

class AuthenticationRepository(BaseRepository):
    def __init__(self):
        super().__init__(User)

    def get_user_by_email(self, email: str):
        return self.get_by_filters({"email": email})


    def create_user(self, name: str, email: str, password: str):
        new_user = User(
            name=name,
            email=email,
            password=password,
            email_verified_at=None
        )
        return self.save(new_user)

    def verify_user(self, user_id: uuid.UUID):
        return self.update_by_id(user_id, {"email_verified_at": datetime.utcnow()})

    def update_user_password(self, user_id: uuid.UUID, password: str):
        return self.update_by_id(user_id, {"password": password})

    def update_data(self, user_id: uuid.UUID, name: str, email: str, password: str):
        return self.update_by_id(user_id, {"name": name, "email": email,"password": password})



