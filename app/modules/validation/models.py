from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Index, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import TenantBaseModel


class ValidationResultStatus(str, enum.Enum):
    VALID = "VALID"
    INVALID = "INVALID"
    EXPIRED = "EXPIRED"
    ALREADY_USED = "ALREADY_USED"


class ValidationSource(str, enum.Enum):
    QR = "QR"
    MANUAL = "MANUAL"
    API = "API"


class CouponValidation(TenantBaseModel):
    __tablename__ = "coupon_validations"
    __table_args__ = (
        UniqueConstraint("coupon_id", name="uq_validation_coupon_id"),
        Index("ix_validation_tenant_id", "tenant_id"),
    )

    coupon_id: Mapped[int] = mapped_column(
        ForeignKey("coupons.id", ondelete="CASCADE"),
        nullable=False,
    )
    operator_id: Mapped[int | None] = mapped_column(nullable=True)
    validated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    result_status: Mapped[ValidationResultStatus] = mapped_column(
        Enum(ValidationResultStatus, name="validation_result_status"),
        nullable=False,
    )
    source: Mapped[ValidationSource | None] = mapped_column(
        Enum(ValidationSource, name="validation_source"),
        nullable=True,
    )
    coupon: Mapped["Coupon"] = relationship("Coupon", back_populates="validation")