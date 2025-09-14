from fastapi import APIRouter, Depends, HTTPException
from typing import List
from ... import models # <-- This is the corrected line
from sqlalchemy.orm import Session
from ...core import blockchain_utils
from ..dependencies import get_db

router = APIRouter()

@router.get("/")
def get_all_pools(db: Session = Depends(get_db)):
    """
    Fetches all created liquidity pair addresses from the Factory contract,
    then enriches them with data from the main database.
    """
    try:
        w3 = blockchain_utils.get_web3_instance()
        factory = blockchain_utils.get_factory_contract(w3)
        if not factory:
            raise HTTPException(status_code=404, detail="Factory contract not found.")

        num_pairs = factory.functions.allPairsLength().call()
        pools = []

        for i in range(num_pairs):
            pair_address = factory.functions.allPairs(i).call()
            pair_contract = blockchain_utils.get_pair_contract(w3, pair_address)
            
            token0_address = pair_contract.functions.token0().call()
            token1_address = pair_contract.functions.token1().call()

            # Find which token is the bond by checking against our DB
            bond = db.query(models.Bond).filter(
                (models.Bond.contract_address == token0_address) |
                (models.Bond.contract_address == token1_address)
            ).first()

            if bond:
                pools.append({
                    "bond_isin": bond.isin,
                    "bond_name": bond.name,
                    "pair_address": pair_address,
                    "bond_token_address": bond.contract_address
                })
        return pools
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{pair_address}/stats")
def get_pool_stats(pair_address: str):
    """
    Fetches the real-time reserves and total supply for a given pair address.
    """
    try:
        w3 = blockchain_utils.get_web3_instance()
        pair_contract = blockchain_utils.get_pair_contract(w3, pair_address)

        reserves = pair_contract.functions.getReserves().call()
        total_supply = pair_contract.functions.totalSupply().call()

        return {
            "reserve0": str(reserves[0]),
            "reserve1": str(reserves[1]),
            "total_supply": str(total_supply)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))