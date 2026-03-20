from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.coupons.models import Coupon
from app.modules.validation.models import CouponValidation


def get_coupon_for_update(session: Session, tenant_id: int, code: str) -> Coupon | None:
    stmt = (
        select(Coupon)
        .where(
            Coupon.tenant_id == tenant_id,
            Coupon.code == code,
        )
        .with_for_update()
    )
    return session.execute(stmt).scalar_one_or_none()


def create_validation(session: Session, validation: CouponValidation) -> CouponValidation:
    session.add(validation)
    session.flush()
    return validation


def mark_coupon_as_used(session: Session, coupon: Coupon) -> Coupon:
    coupon.used_at = datetime.now(UTC)
    session.add(coupon)
    return coupon
