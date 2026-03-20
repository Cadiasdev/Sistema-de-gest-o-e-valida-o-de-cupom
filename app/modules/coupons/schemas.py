from pydantic import BaseModel, ConfigDict


class CouponBase(BaseModel):
    code: str
    campaign_id: int


class CouponRead(CouponBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
