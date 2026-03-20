from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ValidationRequest(BaseModel):
    coupon_code: str


class ValidationRead(BaseModel):
    id: int
    coupon_id: int
    validated_at: datetime

    model_config = ConfigDict(from_attributes=True)
