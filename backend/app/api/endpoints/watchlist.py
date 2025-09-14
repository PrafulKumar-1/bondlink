from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ... import schemas, models
from ..dependencies import get_db, get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[schemas.Bond])
def get_watchlist(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """
    Retrieve the current user's watchlist.
    """
    watchlist_items = db.query(models.Bond).join(models.Watchlist).filter(
        models.Watchlist.user_id == current_user.id
    ).all()
    return watchlist_items

@router.post("/{isin}", status_code=status.HTTP_204_NO_CONTENT)
def add_to_watchlist(
    isin: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """
    Add a bond to the current user's watchlist.
    """
    db_bond = db.query(models.Bond).filter(models.Bond.isin == isin).first()
    if not db_bond:
        raise HTTPException(status_code=404, detail="Bond not found")

    db_watchlist_item = db.query(models.Watchlist).filter(
        models.Watchlist.user_id == current_user.id,
        models.Watchlist.bond_isin == isin
    ).first()

    if not db_watchlist_item:
        new_item = models.Watchlist(user_id=current_user.id, bond_isin=isin)
        db.add(new_item)
        db.commit()
    
    return

@router.delete("/{isin}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_watchlist(
    isin: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """
    Remove a bond from the current user's watchlist.
    """
    db_watchlist_item = db.query(models.Watchlist).filter(
        models.Watchlist.user_id == current_user.id,
        models.Watchlist.bond_isin == isin
    ).first()

    if db_watchlist_item:
        db.delete(db_watchlist_item)
        db.commit()

    return