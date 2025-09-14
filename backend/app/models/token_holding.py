from sqlalchemy import Column, Integer, String, DECIMAL, ForeignKey
from ..core.database import Base

class TokenHolding(Base):
    __tablename__ = "token_holdings"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    bond_isin = Column(String(12), ForeignKey("bonds.isin"), nullable=False)
    quantity = Column(DECIMAL(20, 8), nullable=False)