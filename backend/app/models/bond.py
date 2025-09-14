from sqlalchemy import Column, String, Integer, DECIMAL, DATE
from ..core.database import Base

class Bond(Base):
    __tablename__ = "bonds"

    isin = Column(String(12), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    issuer = Column(String(255), nullable=False)
    face_value = Column(Integer, nullable=False)
    coupon_rate = Column(DECIMAL(5, 2), nullable=False)
    maturity_date = Column(DATE, nullable=False)
    credit_rating = Column(String(10))
    contract_address = Column(String(255), unique=True) # <-- Add this line