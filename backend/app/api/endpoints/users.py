from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ... import crud, models, schemas
from ..dependencies import get_db, get_current_active_user
from datetime import date, timedelta
from typing import List


router = APIRouter()

@router.post("/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.user.get_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.user.create(db=db, obj_in=user)

@router.get("/me", response_model=schemas.User)
def read_users_me(current_user: models.User = Depends(get_current_active_user)):
    return current_user

@router.get("/me/portfolio", response_model=dict)
def read_user_portfolio(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    # Get fiat balance
    fiat_balance = db.query(models.Wallet.fiat_balance).filter(models.Wallet.owner_id == current_user.id).scalar() or 0
    
    # Get all token holdings
    holdings = db.query(models.TokenHolding).filter(models.TokenHolding.owner_id == current_user.id).all()
    
    # In a real system, you would query an AI Oracle for the current price of each bond.
    # For this prototype, we'll simplify and assume the price is 1.0 per token fraction.
    bonds_value = sum(h.quantity for h in holdings)

    # Calculate current total value
    current_total_value = fiat_balance + bonds_value

    # Get yesterday's closing value from the snapshot table
    yesterday = date.today() - timedelta(days=1)
    snapshot = db.query(models.DailyPortfolioSnapshot).filter(
        models.DailyPortfolioSnapshot.owner_id == current_user.id,
        models.DailyPortfolioSnapshot.snapshot_date == yesterday
    ).first()
    
    # If no snapshot exists, use current value so gain/loss is 0
    previous_day_value = snapshot.total_value if snapshot else current_total_value

    # Calculate the gain/loss
    days_gain_loss = current_total_value - previous_day_value
    
    days_gain_loss_percent = 0
    if previous_day_value > 0 and previous_day_value != current_total_value:
        days_gain_loss_percent = (days_gain_loss / previous_day_value) * 100

    return {
        "fiat_balance": fiat_balance,
        "bonds_value": bonds_value,
        "total_value": current_total_value,
        "days_gain_loss": round(days_gain_loss, 2),
        "days_gain_loss_percent": round(days_gain_loss_percent, 2)
    }


@router.get("/me/holdings", response_model=List[schemas.HoldingDetail])
def read_user_holdings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """
    Retrieves a list of all bonds held by the current user,
    joining bond details with the held quantity.
    """
    holdings_query = db.query(
        models.Bond,
        models.TokenHolding.quantity
    ).join(
        models.TokenHolding, models.Bond.isin == models.TokenHolding.bond_isin
    ).filter(
        models.TokenHolding.owner_id == current_user.id
    ).all()

    # Combine the query results into the format expected by the Pydantic schema
    results = []
    for bond_obj, quantity in holdings_query:
        holding_data = bond_obj.__dict__
        holding_data['quantity'] = quantity
        results.append(holding_data)
        
    return results
