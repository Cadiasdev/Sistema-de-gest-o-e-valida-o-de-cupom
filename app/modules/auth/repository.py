from sqlalchemy.orm import Session

from app.modules.auth.models import User


class AuthRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_user_by_email(self, email: str) -> User | None:
        pass

    def get_user_by_id(self, user_id: int) -> User | None:
        pass
