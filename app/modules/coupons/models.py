from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import TenantBaseModel


class Coupon(TenantBaseModel):
    __tablename__ = "coupons"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code", name="uq_coupon_tenant_code"),
        Index("ix_coupon_tenant_code", "tenant_id", "code"),
        Index("ix_coupon_tenant_campaign", "tenant_id", "campaign_id"),
    )

    code: Mapped[str] = mapped_column(String(64), nullable=False)
    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    campaign: Mapped["Campaign"] = relationship("Campaign", back_populates="coupons")
    validation: Mapped["CouponValidation | None"] = relationship(
        "CouponValidation",
        back_populates="coupon",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
