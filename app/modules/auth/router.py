from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import get_current_subject

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token")
def issue_token_placeholder() -> dict[str, str]:
    pass


@router.get("/me")
def read_current_user_placeholder(subject: str = Depends(get_current_subject)) -> dict[str, str]:
    pass
