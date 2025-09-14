
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, aliased
from typing import List
from ... import schemas, crud, models
from ...schemas import admin as admin_schemas
from ...schemas.trade import TradeDetail 
from ..dependencies import get_db, get_current_admin_user
from ...core import blockchain_utils
from ...schemas.pool import PoolCreate

router = APIRouter()

@router.get("/users", response_model=List[schemas.User])
def read_all_users(
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(get_current_admin_user)
):
    """
    Retrieve all users. Admin only.
    """
    users = db.query(models.User).all()
    return users

@router.get("/trades", response_model=List[TradeDetail])
def read_all_trades(
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(get_current_admin_user)
):
    """
    Retrieve all trades with bond and user details. Admin only.
    """
    BuyOrder = aliased(models.Order)
    SellOrder = aliased(models.Order)
    Buyer = aliased(models.User)
    Seller = aliased(models.User)

    trades_query = db.query(
        models.Trade.id,
        models.Trade.bond_isin,
        models.Bond.name.label("bond_name"),
        Buyer.email.label("buyer_email"),
        Seller.email.label("seller_email"),
        models.Trade.quantity,
        models.Trade.price,
        models.Trade.executed_at
    ).join(
        models.Bond, models.Trade.bond_isin == models.Bond.isin
    ).join(
        BuyOrder, models.Trade.buy_order_id == BuyOrder.id
    ).join(
        Buyer, BuyOrder.owner_id == Buyer.id
    ).join(
        SellOrder, models.Trade.sell_order_id == SellOrder.id
    ).join(
        Seller, SellOrder.owner_id == Seller.id
    ).order_by(models.Trade.executed_at.desc()).all()

    return trades_query

@router.post("/users", response_model=schemas.User)
def admin_create_user(
    user_in: admin_schemas.AdminUserCreate,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(get_current_admin_user)
):
    db_user = crud.user.get_by_email(db, email=user_in.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    user_to_create = schemas.UserCreate(email=user_in.email, password=user_in.password)
    new_user = crud.user.create(db=db, obj_in=user_to_create)

    blockchain_address = user_in.blockchain_address or "0x...placeholder..." # Replace with actual generation if needed
    new_wallet = models.Wallet(owner_id=new_user.id, fiat_balance=0, blockchain_address=blockchain_address)
    db.add(new_wallet)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.put("/users/{user_id}/kyc", response_model=schemas.User)
def admin_update_user_kyc(
    user_id: int,
    kyc_update: schemas.KycUpdate,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(get_current_admin_user)
):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    db_user.kyc_status = kyc_update.kyc_status
    db.commit()
    db.refresh(db_user)
    return db_user


@router.delete("/users/{user_id}", response_model=schemas.User)
def admin_delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(get_current_admin_user)
):
    if user_id == admin_user.id:
        raise HTTPException(status_code=400, detail="Admins cannot delete themselves.")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    # Handle cascades
    db.query(models.Order).filter(models.Order.owner_id == user_id).delete(synchronize_session=False)
    db.query(models.TokenHolding).filter(models.TokenHolding.owner_id == user_id).delete(synchronize_session=False)
    db.query(models.Wallet).filter(models.Wallet.owner_id == user_id).delete(synchronize_session=False)
    db.delete(db_user)
    db.commit()
    return db_user

@router.post("/pools", response_model=dict)
def admin_create_pool(
    pool_in: PoolCreate,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(get_current_admin_user)
):
    """
    Creates a new liquidity pool for a given bond. Admin only.
    """
    db_bond = db.query(models.Bond).filter(models.Bond.isin == pool_in.bond_isin).first()
    if not db_bond or not db_bond.contract_address:
        raise HTTPException(status_code=404, detail="Bond or its contract address not found.")

    try:
        w3 = blockchain_utils.get_web3_instance()
        new_pair_address = blockchain_utils.create_liquidity_pool(w3, db_bond.contract_address)
        return {"pair_address": new_pair_address}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create pool: {e}")

@router.post("/bonds", response_model=schemas.Bond)
def admin_create_bond(
    bond: schemas.BondCreate,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(get_current_admin_user)
):
    db_bond = db.query(models.Bond).filter(models.Bond.isin == bond.isin).first()
    if db_bond:
        raise HTTPException(status_code=400, detail="Bond with this ISIN already exists")
    return crud.bond.create(db=db, obj_in=bond)

@router.delete("/bonds/{isin}", response_model=schemas.Bond)
def admin_delete_bond(
    isin: str,
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(get_current_admin_user)
):
    db_bond = db.query(models.Bond).filter(models.Bond.isin == isin).first()
    if db_bond is None:
        raise HTTPException(status_code=404, detail="Bond not found")
    db.query(models.Trade).filter(models.Trade.bond_isin == isin).delete(synchronize_session=False)
    db.query(models.Order).filter(models.Order.bond_isin == isin).delete(synchronize_session=False)
    db.query(models.TokenHolding).filter(models.TokenHolding.bond_isin == isin).delete(synchronize_session=False)
    db.delete(db_bond)
    db.commit()
    return db_bond