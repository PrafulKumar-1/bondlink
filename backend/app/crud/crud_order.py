from sqlalchemy.orm import Session
from.base import CRUDBase
from..models.order import Order
from..schemas.order import OrderCreate

class CRUDOrder(CRUDBase[Order, OrderCreate, OrderCreate]):
    def create_with_owner(self, db: Session, *, obj_in: OrderCreate, owner_id: int) -> Order:
        obj_in_data = obj_in.dict()
        db_obj = self.model(**obj_in_data, owner_id=owner_id)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

order = CRUDOrder(Order)