from sqlalchemy import Column, Integer, String, DECIMAL, ForeignKey, TIMESTAMP, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from..core.database import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    bond_isin = Column(String(12), ForeignKey("bonds.isin"), nullable=False)

    side = Column(Enum("BUY", "SELL", name="order_side_enum"), nullable=False)
    order_type = Column(Enum("LIMIT", "MARKET", name="order_type_enum"), nullable=False)

    quantity = Column(DECIMAL(20, 8), nullable=False)
    price = Column(DECIMAL(15, 4)) # Can be null for MARKET orders

    status = Column(String(50), default="PENDING", nullable=False) # PENDING, OPEN, PARTIALLY_FILLED, FILLED, CANCELED
    created_at = Column(TIMESTAMP, server_default=func.now())

    owner = relationship("User", back_populates="orders")
    bond = relationship("Bond")