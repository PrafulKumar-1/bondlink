from sqlalchemy import Column, Integer, DATE, DECIMAL, ForeignKey
from ..core.database import Base

class DailyPortfolioSnapshot(Base):
    __tablename__ = "daily_portfolio_snapshots"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    snapshot_date = Column(DATE, nullable=False)
    total_value = Column(DECIMAL(15, 2), nullable=False)