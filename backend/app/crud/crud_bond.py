from.base import CRUDBase
from..models.bond import Bond
from..schemas.bond import BondCreate

class CRUDBond(CRUDBase):
    pass

bond = CRUDBond(Bond)