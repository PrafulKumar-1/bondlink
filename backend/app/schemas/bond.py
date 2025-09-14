from pydantic import BaseModel, ConfigDict
from datetime import date
from typing import List, Optional

class BondBase(BaseModel):
    isin: str
    name: str
    issuer: str
    face_value: int
    coupon_rate: float
    maturity_date: date
    credit_rating: str | None = None

class BondCreate(BondBase):
    pass

class Bond(BondBase):
    model_config = ConfigDict(from_attributes=True)


class HoldingDetail(BondBase):
    quantity: float

    model_config = ConfigDict(from_attributes=True)

class PriceHistoryPoint(BaseModel):
    price_date: date
    predicted_price: float
    model_config = ConfigDict(from_attributes=True)

class RatingHistoryPoint(BaseModel):
    rating_date: date
    credit_rating: str
    agency: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class BondDetail(BondBase):
    price_history: List[PriceHistoryPoint] = []
    rating_history: List[RatingHistoryPoint] = []