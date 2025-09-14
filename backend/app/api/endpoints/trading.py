from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.orm import Session
from ... import schemas, crud, models
from ..dependencies import get_db, get_current_active_user
from ...core.matching_engine import matching_engine
from ...core.blockchain_utils import settle_trade_on_chain  # <-- Import the new function

router = APIRouter()

@router.post("/orders", response_model=schemas.Order)
def create_order(
    order: schemas.OrderCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    if current_user.kyc_status != "validated":
        raise HTTPException(status_code=403, detail="KYC not validated")

    if order.order_type == schemas.OrderType.LIMIT and order.price is None:
        raise HTTPException(status_code=400, detail="Price is required for LIMIT orders")

    # Basic balance checks (simplified)
    if order.side == schemas.OrderSide.BUY:
        wallet = db.query(models.Wallet).filter(models.Wallet.owner_id == current_user.id).first()
        if not wallet or wallet.fiat_balance < (order.quantity * order.price):
            raise HTTPException(status_code=400, detail="Insufficient fiat balance")
    else: # SELL
        holding = db.query(models.TokenHolding).filter(
            models.TokenHolding.owner_id == current_user.id,
            models.TokenHolding.bond_isin == order.bond_isin
        ).first()
        if not holding or holding.quantity < order.quantity:
            raise HTTPException(status_code=400, detail="Insufficient token holdings")

    db_order = crud.order.create_with_owner(db=db, obj_in=order, owner_id=current_user.id)
    
    trades = matching_engine.process_order(db_order)

    if trades:
        processed_trades = []
        try:
            # --- Off-Chain Database Settlement ---
            with db.begin_nested():
                for trade_info in trades:
                    buy_order = db.query(models.Order).filter(models.Order.id == trade_info["buy_order_id"]).with_for_update().one()
                    sell_order = db.query(models.Order).filter(models.Order.id == trade_info["sell_order_id"]).with_for_update().one()

                    buyer_wallet = db.query(models.Wallet).filter(models.Wallet.owner_id == buy_order.owner_id).with_for_update().one()
                    seller_wallet = db.query(models.Wallet).filter(models.Wallet.owner_id == sell_order.owner_id).with_for_update().one()

                    trade_value = trade_info["quantity"] * trade_info["price"]
                    
                    buyer_wallet.fiat_balance -= trade_value
                    seller_wallet.fiat_balance += trade_value
                    
                    seller_holding = db.query(models.TokenHolding).filter(models.TokenHolding.owner_id == sell_order.owner_id, models.TokenHolding.bond_isin == sell_order.bond_isin).with_for_update().first()
                    if seller_holding:
                        seller_holding.quantity -= trade_info["quantity"]
                    
                    buyer_holding = db.query(models.TokenHolding).filter(models.TokenHolding.owner_id == buy_order.owner_id, models.TokenHolding.bond_isin == buy_order.bond_isin).with_for_update().first()
                    if buyer_holding:
                        buyer_holding.quantity += trade_info["quantity"]
                    else:
                        new_holding = models.TokenHolding(owner_id=buy_order.owner_id, bond_isin=buy_order.bond_isin, quantity=trade_info["quantity"])
                        db.add(new_holding)
                        
                    new_trade = models.Trade(**trade_info, bond_isin=buy_order.bond_isin)
                    db.add(new_trade)
                    processed_trades.append(new_trade)
            db.commit()

            # --- On-Chain Blockchain Settlement ---
            for trade in processed_trades:
                bond = db.query(models.Bond).filter(models.Bond.isin == trade.bond_isin).first()
                settle_trade_on_chain(db, trade.__dict__, bond)

        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"An error occurred during trade settlement: {e}")

    # Update final order status in the DB
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order


@router.get("/orders/open", response_model=List[schemas.Order])
def get_open_orders(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """
    Get all orders for the current user that are not filled or canceled.
    """
    open_orders = db.query(models.Order).filter(
        models.Order.owner_id == current_user.id,
        models.Order.status.in_(["OPEN", "PARTIALLY_FILLED"])
    ).order_by(models.Order.created_at.desc()).all()
    return open_orders

@router.delete("/orders/{order_id}", response_model=schemas.Order)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """
    Cancel an open order.
    """
    db_order = db.query(models.Order).filter(
        models.Order.id == order_id,
        models.Order.owner_id == current_user.id
    ).first()

    if not db_order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if db_order.status not in ["OPEN", "PARTIALLY_FILLED"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only open orders can be canceled")

    # Cancel in the matching engine first
    matching_engine.cancel_order(order_id)
    
    # Update status in the database
    db_order.status = "CANCELED"
    db.commit()
    db.refresh(db_order)
    
    return db_order