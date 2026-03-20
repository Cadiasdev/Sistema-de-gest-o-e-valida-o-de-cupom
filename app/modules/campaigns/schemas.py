from pydantic import BaseModel, ConfigDict


class CampaignBase(BaseModel):
    name: str


class CampaignRead(CampaignBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
