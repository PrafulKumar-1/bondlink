from pydantic import BaseModel, Field, ConfigDict
from enum import Enum
from typing import Optional

class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderType(str, Enum):
    LIMIT = "LIMIT"
    MARKET = "MARKET"

# A base with fields common to both creating and viewing an order
class OrderBase(BaseModel):
    bond_isin: str = Field(..., min_length=12, max_length=12)
    side: OrderSide
    order_type: OrderType
    price: Optional[float] = Field(None, gt=0)

# Schema used for CREATING orders. Quantity MUST be greater than 0.
class OrderCreate(OrderBase):
    quantity: float = Field(..., gt=0)

# Schema used for API RESPONSES. Quantity can be 0 for a filled order.
class Order(OrderBase):
    id: int
    owner_id: int
    status: str
    quantity: float # No 'gt=0' validation

    model_config = ConfigDict(from_attributes=True)