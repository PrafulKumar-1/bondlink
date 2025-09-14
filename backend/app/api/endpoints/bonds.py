from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ... import crud, models, schemas
from ..dependencies import get_db

router = APIRouter()

@router.post("/", response_model=schemas.Bond)
def create_bond(bond: schemas.BondCreate, db: Session = Depends(get_db)):
    # In a real system, this would be a privileged endpoint
    db_bond = db.query(models.Bond).filter(models.Bond.isin == bond.isin).first()
    if db_bond:
        raise HTTPException(status_code=400, detail="Bond with this ISIN already exists")
    return crud.bond.create(db=db, obj_in=bond)


@router.get("/", response_model=List[schemas.Bond])
def read_bonds(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    db_bonds = crud.bond.get_multi(db, skip=skip, limit=limit)
    # This line explicitly converts each database object to a Pydantic model,
    # resolving the serialization error.
    return [schemas.Bond.model_validate(bond) for bond in db_bonds]

@router.get("/{isin}/details", response_model=schemas.BondDetail)
def get_bond_details(isin: str, db: Session = Depends(get_db)):
    """
    Get comprehensive details for a single bond, including historical data.
    """
    db_bond = db.query(models.Bond).filter(models.Bond.isin == isin).first()
    if db_bond is None:
        raise HTTPException(status_code=404, detail="Bond not found")

    price_history = db.query(models.AiPriceHistory).filter(models.AiPriceHistory.bond_isin == isin).order_by(models.AiPriceHistory.price_date).all()
    rating_history = db.query(models.CreditRatingHistory).filter(models.CreditRatingHistory.bond_isin == isin).order_by(models.CreditRatingHistory.rating_date).all()

    # Combine all data into a single response object
    bond_details = db_bond.__dict__
    bond_details['price_history'] = price_history
    bond_details['rating_history'] = rating_history
    
    return bond_details