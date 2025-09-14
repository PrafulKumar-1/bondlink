from sqlalchemy import Column, Integer, String, DECIMAL, DATE, ForeignKey
from ..core.database import Base

class AiPriceHistory(Base):
    __tablename__ = "ai_price_history"
    
    id = Column(Integer, primary_key=True, index=True)
    bond_isin = Column(String(12), ForeignKey("bonds.isin"), nullable=False)
    price_date = Column(DATE, nullable=False)
    predicted_price = Column(DECIMAL(15, 4), nullable=False)