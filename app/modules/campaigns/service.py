from datetime import UTC, datetime
from typing import TypedDict

from sqlalchemy.orm import Session

from app.modules.campaigns.models import Campaign, CampaignStatus
from app.modules.campaigns.repository import (
    create,
    get_by_id,
    list as list_repository,
    save,
    update,
)

DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 100


class CampaignNotFoundError(Exception):
    pass


class CampaignValidationError(Exception):
    pass


class CampaignCreateInput(TypedDict):
    name: str
    description: str | None
    start_date: datetime
    end_date: datetime


class CampaignUpdateInput(TypedDict, total=False):
    name: str
    description: str | None
    start_date: datetime
    end_date: datetime
    status: CampaignStatus


def _now_utc() -> datetime:
    return datetime.now(UTC)


def _ensure_aware(dt: datetime, field_name: str) -> datetime:
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise CampaignValidationError(f"{field_name} must be timezone-aware")
    return dt


def _validate_date_range(start_date: datetime, end_date: datetime) -> None:
    _ensure_aware(start_date, "start_date")
    _ensure_aware(end_date, "end_date")
    if start_date >= end_date:
        raise CampaignValidationError("start_date must be earlier than end_date")


def _validate_transition(current: CampaignStatus, target: CampaignStatus) -> None:
    if current == target:
        return

    allowed: dict[CampaignStatus, set[CampaignStatus]] = {
        CampaignStatus.ACTIVE: {CampaignStatus.PAUSED, CampaignStatus.ENDED},
        CampaignStatus.PAUSED: {CampaignStatus.ACTIVE},
        CampaignStatus.ENDED: set(),
    }

    if target not in allowed[current]:
        raise CampaignValidationError(f"invalid status transition: {current.value} -> {target.value}")


def create_campaign(
    tenant_id: int,
    payload: CampaignCreateInput,
    session: Session,
) -> Campaign:
    start_date = _ensure_aware(payload["start_date"], "start_date")
    end_date = _ensure_aware(payload["end_date"], "end_date")
    _validate_date_range(start_date, end_date)

    campaign = Campaign(
        tenant_id=tenant_id,
        name=payload["name"],
        description=payload.get("description"),
        start_date=start_date,
        end_date=end_date,
        status=CampaignStatus.ACTIVE,
    )

    with session.begin():
        return create(session=session, campaign=campaign)


def update_campaign(
    tenant_id: int,
    campaign_id: int,
    payload: CampaignUpdateInput,
    session: Session,
) -> Campaign:
    if not payload:
        raise CampaignValidationError("no fields provided for update")

    with session.begin():
        campaign = get_by_id(session=session, tenant_id=tenant_id, campaign_id=campaign_id)
        if campaign is None:
            raise CampaignNotFoundError("campaign not found")

        if campaign.status == CampaignStatus.ENDED:
            raise CampaignValidationError("ended campaigns cannot be updated")

        now = _now_utc()
        start_date = payload.get("start_date", campaign.start_date)
        end_date = payload.get("end_date", campaign.end_date)
        _validate_date_range(start_date, end_date)

        dates_changed = (
            ("start_date" in payload and payload["start_date"] != campaign.start_date)
            or ("end_date" in payload and payload["end_date"] != campaign.end_date)
        )
        if dates_changed and now >= campaign.start_date:
            raise CampaignValidationError("campaign dates cannot be changed after campaign start")

        target_status = payload.get("status", campaign.status)
        _validate_transition(campaign.status, target_status)

        update_data: CampaignUpdateInput = {}
        if "name" in payload:
            update_data["name"] = payload["name"]
        if "description" in payload:
            update_data["description"] = payload["description"]
        if "start_date" in payload:
            update_data["start_date"] = start_date
        if "end_date" in payload:
            update_data["end_date"] = end_date
        if "status" in payload:
            update_data["status"] = target_status

        return update(session=session, campaign=campaign, data=update_data)


def list_campaigns(
    tenant_id: int,
    session: Session,
    offset: int = 0,
    limit: int = DEFAULT_PAGE_SIZE,
) -> list[Campaign]:
    if offset < 0:
        raise CampaignValidationError("offset must be greater than or equal to 0")
    if limit <= 0:
        raise CampaignValidationError("limit must be greater than 0")
    if limit > MAX_PAGE_SIZE:
        raise CampaignValidationError(f"limit must be less than or equal to {MAX_PAGE_SIZE}")

    return list_repository(session=session, tenant_id=tenant_id, offset=offset, limit=limit)


def get_campaign_by_id(tenant_id: int, campaign_id: int, session: Session) -> Campaign:
    campaign = get_by_id(session=session, tenant_id=tenant_id, campaign_id=campaign_id)
    if campaign is None:
        raise CampaignNotFoundError("campaign not found")
    return campaign


def pause_campaign(tenant_id: int, campaign_id: int, session: Session) -> Campaign:
    with session.begin():
        campaign = get_by_id(session=session, tenant_id=tenant_id, campaign_id=campaign_id)
        if campaign is None:
            raise CampaignNotFoundError("campaign not found")

        if campaign.status == CampaignStatus.ENDED:
            raise CampaignValidationError("ended campaigns cannot be paused")

        _validate_transition(campaign.status, CampaignStatus.PAUSED)
        campaign.status = CampaignStatus.PAUSED
        return save(session=session, campaign=campaign)


def end_campaign(tenant_id: int, campaign_id: int, session: Session) -> Campaign:
    with session.begin():
        campaign = get_by_id(session=session, tenant_id=tenant_id, campaign_id=campaign_id)
        if campaign is None:
            raise CampaignNotFoundError("campaign not found")

        if campaign.status == CampaignStatus.PAUSED:
            raise CampaignValidationError("paused campaigns cannot be ended directly")

        _validate_transition(campaign.status, CampaignStatus.ENDED)
        campaign.status = CampaignStatus.ENDED
        return save(session=session, campaign=campaign)
