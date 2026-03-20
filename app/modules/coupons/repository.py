from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.coupons.models import Coupon


def bulk_insert_coupons(session: Session, coupons: list[Coupon]) -> None:
    session.add_all(coupons)


def existing_codes(session: Session, tenant_id: int, codes: Iterable[str]) -> set[str]:
    code_set = {code for code in codes}
    if not code_set:
        return set()

    stmt = select(Coupon.code).where(
        Coupon.tenant_id == tenant_id,
        Coupon.code.in_(code_set),
    )
    return set(session.scalars(stmt).all())
