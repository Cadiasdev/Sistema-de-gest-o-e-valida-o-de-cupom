from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db as get_db_session
from app.modules.validation.service import validate_coupon

router = APIRouter(prefix="/validation", tags=["validation"])


class ValidateCouponRequest(BaseModel):
    coupon_code: str
    operator_id: int | None = None


class ValidateCouponResponse(BaseModel):
    status: Literal["VALID", "INVALID", "EXPIRED", "ALREADY_USED"]
    coupon_code: str
    validated_at: datetime
    details: str | None = None


@router.post(
    "/validate",
    response_model=ValidateCouponResponse,
    status_code=status.HTTP_200_OK,
)
def validate_coupon_endpoint(
    payload: ValidateCouponRequest,
    session: Session = Depends(get_db_session),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
) -> ValidateCouponResponse:
    if x_tenant_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required header: X-Tenant-ID",
        )

    try:
        tenant_id = int(x_tenant_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid X-Tenant-ID header",
        ) from exc

    try:
        result = validate_coupon(
            session=session,
            tenant_id=tenant_id,
            coupon_code=payload.coupon_code,
            operator_id=payload.operator_id,
        )
        return ValidateCouponResponse(**result)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc
