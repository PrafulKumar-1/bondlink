from pydantic import BaseModel

class PoolCreate(BaseModel):
    bond_isin: str