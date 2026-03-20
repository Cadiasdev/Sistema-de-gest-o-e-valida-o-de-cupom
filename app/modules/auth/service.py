from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import UserRead


class AuthService:
    def __init__(self, repository: AuthRepository) -> None:
        self.repository = repository

    def get_current_user(self, user_id: int) -> UserRead | None:
        pass
