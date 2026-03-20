from datetime import UTC, datetime
from typing import Literal, TypedDict

from sqlalchemy.orm import Session

from app.modules.campaigns.models import CampaignStatus
from app.modules.validation.models import (
    CouponValidation,
    ValidationResultStatus,
    ValidationSource,
)
from app.modules.validation.repository import (
    create_validation,
    get_coupon_for_update,
    mark_coupon_as_used,
)


class CouponValidationResponse(TypedDict):
    status: Literal["VALID", "INVALID", "EXPIRED", "ALREADY_USED"]
    coupon_code: str
    validated_at: datetime
    details: str | None


def validate_coupon(
    session: Session,
    tenant_id: int,
    coupon_code: str,
    operator_id: int | None = None,
) -> CouponValidationResponse:
    validated_at = datetime.now(UTC)

    with session.begin():
        coupon = get_coupon_for_update(session=session, tenant_id=tenant_id, code=coupon_code)

        if coupon is None:
            return {
                "status": ValidationResultStatus.INVALID.value,
                "coupon_code": coupon_code,
                "validated_at": validated_at,
                "details": "Coupon not found.",
            }

        status = ValidationResultStatus.VALID
        details: str | None = None

        existing_validation = coupon.validation
        if coupon.used_at is not None or (
            existing_validation is not None
            and existing_validation.result_status == ValidationResultStatus.VALID
        ):
            status = ValidationResultStatus.ALREADY_USED
            details = "Coupon has already been used."
        elif coupon.expires_at is not None and coupon.expires_at < validated_at:
            status = ValidationResultStatus.EXPIRED
            details = "Coupon is expired."
        elif coupon.campaign is None or coupon.campaign.status != CampaignStatus.ACTIVE:
            status = ValidationResultStatus.INVALID
            details = "Campaign is not active."

        validation = CouponValidation(
            tenant_id=tenant_id,
            coupon_id=coupon.id,
            operator_id=operator_id,
            validated_at=validated_at,
            result_status=status,
            source=ValidationSource.API,
        )
        create_validation(session=session, validation=validation)

        if status == ValidationResultStatus.VALID:
            mark_coupon_as_used(session=session, coupon=coupon)

        return {
            "status": status.value,
            "coupon_code": coupon_code,
            "validated_at": validation.validated_at,
            "details": details,
        }
