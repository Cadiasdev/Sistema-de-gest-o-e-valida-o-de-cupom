from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Enum, String
from sqlalchemy.orm import Mapped, relationship, mapped_column

from app.db.base import TenantBaseModel


class CampaignStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    ENDED = "ENDED"


class Campaign(TenantBaseModel):
    __tablename__ = "campaigns"
    __table_args__ = (
        CheckConstraint("start_date < end_date", name="ck_campaign_dates"),
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[CampaignStatus] = mapped_column(
        Enum(CampaignStatus, name="campaign_status"),
        nullable=False,
        default=CampaignStatus.ACTIVE,
    )

    coupons: Mapped[list["Coupon"]] = relationship(
        "Coupon",
        back_populates="campaign",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
