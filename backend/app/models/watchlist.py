from sqlalchemy import Column, Integer, String, ForeignKey
from ..core.database import Base

class Watchlist(Base):
    __tablename__ = "watchlists"
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    bond_isin = Column(String(12), ForeignKey("bonds.isin"), primary_key=True)