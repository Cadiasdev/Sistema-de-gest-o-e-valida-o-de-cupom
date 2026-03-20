from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db as get_db_session
from app.modules.coupons.service import generate_coupons

router = APIRouter(prefix="/coupons", tags=["coupons"])


class GenerateCouponsRequest(BaseModel):
    campaign_id: int
    quantity: int


class GenerateCouponsResponse(BaseModel):
    created: int


@router.post(
    "/generate",
    response_model=GenerateCouponsResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_coupons_endpoint(
    payload: GenerateCouponsRequest,
    session: Session = Depends(get_db_session),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
) -> GenerateCouponsResponse:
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
        result = generate_coupons(
            tenant_id=tenant_id,
            campaign_id=payload.campaign_id,
            quantity=payload.quantity,
            session=session,
        )
        return GenerateCouponsResponse(**result)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc
