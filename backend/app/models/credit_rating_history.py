from sqlalchemy import Column, Integer, String, DATE, ForeignKey
from ..core.database import Base

class CreditRatingHistory(Base):
    __tablename__ = "credit_rating_history"
    
    id = Column(Integer, primary_key=True, index=True)
    bond_isin = Column(String(12), ForeignKey("bonds.isin"), nullable=False)
    rating_date = Column(DATE, nullable=False)
    credit_rating = Column(String(10), nullable=False)
    agency = Column(String(50))