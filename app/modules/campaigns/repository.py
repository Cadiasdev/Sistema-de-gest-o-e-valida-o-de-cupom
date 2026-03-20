from __future__ import annotations

import builtins
from collections.abc import Mapping
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.campaigns.models import Campaign


def create(session: Session, campaign: Campaign) -> Campaign:
    session.add(campaign)
    session.flush()
    session.refresh(campaign)
    return campaign


def get_by_id(session: Session, tenant_id: int, campaign_id: int) -> Campaign | None:
    stmt = select(Campaign).where(
        Campaign.tenant_id == tenant_id,
        Campaign.id == campaign_id,
    )
    return session.execute(stmt).scalar_one_or_none()


def list(
    session: Session,
    tenant_id: int,
    offset: int = 0,
    limit: int = 50,
) -> list[Campaign]:
    stmt = (
        select(Campaign)
        .where(Campaign.tenant_id == tenant_id)
        .offset(offset)
        .limit(limit)
        .order_by(Campaign.created_at.desc(), Campaign.id.desc())
    )
    return builtins.list(session.scalars(stmt).all())


def update(session: Session, campaign: Campaign, data: Mapping[str, Any]) -> Campaign:
    for field, value in data.items():
        setattr(campaign, field, value)
    session.flush()
    return campaign


def save(session: Session, campaign: Campaign) -> Campaign:
    session.add(campaign)
    session.flush()
    return campaign
