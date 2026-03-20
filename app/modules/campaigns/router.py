from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.db.session import get_db as get_db_session
from app.modules.campaigns.models import Campaign, CampaignStatus
from app.modules.campaigns.service import (
    CampaignNotFoundError,
    CampaignValidationError,
    create_campaign,
    end_campaign,
    get_campaign_by_id,
    list_campaigns,
    pause_campaign,
    update_campaign,
)

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


class CampaignCreate(BaseModel):
    name: str
    description: str | None = None
    start_date: datetime
    end_date: datetime


class CampaignUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    status: Literal["ACTIVE", "PAUSED", "ENDED"] | None = None


class CampaignResponse(BaseModel):
    id: int
    name: str
    description: str | None
    start_date: datetime
    end_date: datetime
    status: Literal["ACTIVE", "PAUSED", "ENDED"]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


def _parse_tenant_id(x_tenant_id: str | None) -> int:
    if x_tenant_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required header: X-Tenant-ID",
        )

    try:
        return int(x_tenant_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid X-Tenant-ID header",
        ) from exc


def _to_response(campaign: Campaign) -> CampaignResponse:
    return CampaignResponse.model_validate(campaign)


@router.post("", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
def create_campaign_endpoint(
    payload: CampaignCreate,
    session: Session = Depends(get_db_session),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
) -> CampaignResponse:
    tenant_id = _parse_tenant_id(x_tenant_id)

    try:
        campaign = create_campaign(
            tenant_id=tenant_id,
            payload=payload.model_dump(),
            session=session,
        )
        return _to_response(campaign)
    except CampaignValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.get("", response_model=list[CampaignResponse], status_code=status.HTTP_200_OK)
def list_campaigns_endpoint(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    session: Session = Depends(get_db_session),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
) -> list[CampaignResponse]:
    tenant_id = _parse_tenant_id(x_tenant_id)

    try:
        campaigns = list_campaigns(
            tenant_id=tenant_id,
            session=session,
            offset=offset,
            limit=limit,
        )
        return [_to_response(campaign) for campaign in campaigns]
    except CampaignValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.get("/{campaign_id}", response_model=CampaignResponse, status_code=status.HTTP_200_OK)
def get_campaign_by_id_endpoint(
    campaign_id: int,
    session: Session = Depends(get_db_session),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
) -> CampaignResponse:
    tenant_id = _parse_tenant_id(x_tenant_id)

    try:
        campaign = get_campaign_by_id(
            tenant_id=tenant_id,
            campaign_id=campaign_id,
            session=session,
        )
        return _to_response(campaign)
    except CampaignNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.patch("/{campaign_id}", response_model=CampaignResponse, status_code=status.HTTP_200_OK)
def update_campaign_endpoint(
    campaign_id: int,
    payload: CampaignUpdate,
    session: Session = Depends(get_db_session),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
) -> CampaignResponse:
    tenant_id = _parse_tenant_id(x_tenant_id)

    update_data = payload.model_dump(exclude_unset=True)
    if "status" in update_data and update_data["status"] is not None:
        update_data["status"] = CampaignStatus(update_data["status"])

    try:
        campaign = update_campaign(
            tenant_id=tenant_id,
            campaign_id=campaign_id,
            payload=update_data,
            session=session,
        )
        return _to_response(campaign)
    except CampaignNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except CampaignValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.post("/{campaign_id}/pause", response_model=CampaignResponse, status_code=status.HTTP_200_OK)
def pause_campaign_endpoint(
    campaign_id: int,
    session: Session = Depends(get_db_session),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
) -> CampaignResponse:
    tenant_id = _parse_tenant_id(x_tenant_id)

    try:
        campaign = pause_campaign(
            tenant_id=tenant_id,
            campaign_id=campaign_id,
            session=session,
        )
        return _to_response(campaign)
    except CampaignNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except CampaignValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.post("/{campaign_id}/end", response_model=CampaignResponse, status_code=status.HTTP_200_OK)
def end_campaign_endpoint(
    campaign_id: int,
    session: Session = Depends(get_db_session),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
) -> CampaignResponse:
    tenant_id = _parse_tenant_id(x_tenant_id)

    try:
        campaign = end_campaign(
            tenant_id=tenant_id,
            campaign_id=campaign_id,
            session=session,
        )
        return _to_response(campaign)
    except CampaignNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except CampaignValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc
