from sqlalchemy import Column, Integer, String, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from..core.database import Base

class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    fiat_balance = Column(DECIMAL(15, 2), default=0.00, nullable=False)
    blockchain_address = Column(String(255), nullable=False, unique=True)

    owner = relationship("User", back_populates="wallet")