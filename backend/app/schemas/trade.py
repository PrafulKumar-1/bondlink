from pydantic import BaseModel, ConfigDict
from datetime import datetime

class TradeDetail(BaseModel):
    id: int
    bond_isin: str
    bond_name: str
    buyer_email: str
    seller_email: str
    quantity: float
    price: float
    executed_at: datetime

    model_config = ConfigDict(from_attributes=True)