import secrets
from collections.abc import Sequence
from typing import TypedDict

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.coupons.models import Coupon
from app.modules.coupons.repository import bulk_insert_coupons, existing_codes

MAX_QUANTITY = 10_000
BATCH_SIZE = 1_000
MAX_INSERT_RETRIES = 3


class GenerateCouponsResult(TypedDict):
    created: int


def _normalize_code(raw_code: str) -> str:
    return "".join(ch for ch in raw_code.upper() if ch.isalnum())


def _new_code(excluded: set[str]) -> str:
    while True:
        candidate = _normalize_code(secrets.token_urlsafe(8))
        if candidate and candidate not in excluded:
            return candidate


def _generate_codes(count: int, excluded: set[str] | None = None) -> list[str]:
    excluded_codes = set(excluded or set())
    codes: list[str] = []
    while len(codes) < count:
        code = _new_code(excluded_codes)
        excluded_codes.add(code)
        codes.append(code)
    return codes


def _replace_failed_codes(codes: Sequence[str], failed_codes: set[str]) -> list[str]:
    if not failed_codes:
        return list(codes)

    kept = [code for code in codes if code not in failed_codes]
    exclude = set(kept)
    regenerated = _generate_codes(len(failed_codes), excluded=exclude)
    return kept + regenerated


def _insert_chunk_with_retry(
    session: Session,
    tenant_id: int,
    campaign_id: int,
    chunk_size: int,
) -> int:
    codes = _generate_codes(chunk_size)
    retries = 0

    while True:
        in_use = existing_codes(session=session, tenant_id=tenant_id, codes=codes)
        if in_use:
            codes = _replace_failed_codes(codes, in_use)

        coupons = [
            Coupon(
                tenant_id=tenant_id,
                campaign_id=campaign_id,
                code=code,
            )
            for code in codes
        ]

        try:
            with session.begin_nested():
                bulk_insert_coupons(session=session, coupons=coupons)
                session.flush()
            return len(coupons)
        except IntegrityError:
            retries += 1
            if retries >= MAX_INSERT_RETRIES:
                raise

            collided = existing_codes(session=session, tenant_id=tenant_id, codes=codes)
            failed_codes = collided or set(codes)
            codes = _replace_failed_codes(codes, failed_codes)


def generate_coupons(
    tenant_id: int,
    campaign_id: int,
    quantity: int,
    session: Session,
) -> GenerateCouponsResult:
    if quantity <= 0 or quantity > MAX_QUANTITY:
        raise ValueError("quantity must be greater than 0 and less than or equal to 10_000")

    created = 0

    with session.begin():
        remaining = quantity
        while remaining > 0:
            chunk_size = min(BATCH_SIZE, remaining)
            inserted = _insert_chunk_with_retry(
                session=session,
                tenant_id=tenant_id,
                campaign_id=campaign_id,
                chunk_size=chunk_size,
            )
            created += inserted
            remaining -= inserted

    return {"created": created}
