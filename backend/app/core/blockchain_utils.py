import json
import os
from web3 import Web3
from sqlalchemy.orm import Session
from .. import models

# --- Configuration ---
ABI_PATH = os.path.join(os.path.dirname(__file__), "../../../smart-contracts/artifacts/contracts/BondToken.sol/BondToken.json")
HARDHAT_NODE_URL = "http://127.0.0.1:8545"

def get_web3_instance():
    """Establishes connection to the blockchain node and returns a web3 instance."""
    w3 = Web3(Web3.HTTPProvider(HARDHAT_NODE_URL))
    if not w3.is_connected():
        raise ConnectionError("Could not connect to the Hardhat node.")
    return w3

def create_new_blockchain_account():
    """Creates a new Ethereum account and returns its checksum address."""
    w3 = get_web3_instance()
    account = w3.eth.account.create()
    return w3.to_checksum_address(account.address)

def load_contract_abi_and_bytecode():
    """Loads the contract ABI and bytecode from the JSON artifact file."""
    try:
        with open(ABI_PATH, 'r') as f:
            artifact = json.load(f)
            return artifact['abi'], artifact['bytecode']
    except FileNotFoundError:
        print(f"ERROR: ABI file not found at {ABI_PATH}. Please compile your smart contracts.")
        return None, None

def deploy_new_bond_contract(w3: Web3, name: str, symbol: str, isin: str, initial_supply: int, decimals: int) -> str:
    """Deploys a new BondToken contract and returns its checksum address."""
    abi, bytecode = load_contract_abi_and_bytecode()
    if not abi or not bytecode:
        raise ValueError("Could not load contract ABI or bytecode.")

    platform_owner = w3.to_checksum_address(w3.eth.accounts[0])
    BondToken = w3.eth.contract(abi=abi, bytecode=bytecode)
    
    tx_hash = BondToken.constructor(name, symbol, isin, 0).transact({'from': platform_owner})
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    contract_address = w3.to_checksum_address(tx_receipt.contractAddress)
    contract_instance = w3.eth.contract(address=contract_address, abi=abi)
    
    kyc_tx_hash = contract_instance.functions.setKycStatus(platform_owner, True).transact({'from': platform_owner})
    w3.eth.wait_for_transaction_receipt(kyc_tx_hash)
    
    supply_in_smallest_unit = initial_supply * (10**decimals)
    mint_tx_hash = contract_instance.functions.issue(platform_owner, supply_in_smallest_unit).transact({'from': platform_owner})
    w3.eth.wait_for_transaction_receipt(mint_tx_hash)

    print(f"Deployed and funded new contract for {symbol} at {contract_address}")
    return contract_address

def settle_trade_on_chain(db: Session, trade_info: dict, bond: models.Bond):
    """
    Connects to the blockchain and settles a trade by transferring tokens.
    """
    if not bond.contract_address:
        return

    abi, _ = load_contract_abi_and_bytecode()
    if not abi:
        return

    try:
        w3 = get_web3_instance()
        
        # --- FIX: Convert all addresses to checksum format ---
        checksum_contract_address = w3.to_checksum_address(bond.contract_address)
        token_contract = w3.eth.contract(address=checksum_contract_address, abi=abi)
        
        buy_order = db.query(models.Order).filter(models.Order.id == trade_info["buy_order_id"]).one()
        buyer_wallet = db.query(models.Wallet).filter(models.Wallet.owner_id == buy_order.owner_id).one()
        
        checksum_buyer_address = w3.to_checksum_address(buyer_wallet.blockchain_address)
        checksum_platform_owner = w3.to_checksum_address(w3.eth.accounts[0])
        
        decimals = 2 
        amount_in_smallest_unit = int(float(trade_info["quantity"]) * (10**decimals))

        
        
        kyc_tx_hash = token_contract.functions.setKycStatus(checksum_buyer_address, True).transact({'from': checksum_platform_owner})
        w3.eth.wait_for_transaction_receipt(kyc_tx_hash)
        
        tx_hash = token_contract.functions.transfer(
            checksum_buyer_address,
            amount_in_smallest_unit
        ).transact({'from': checksum_platform_owner})
        
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

        

    except Exception as e:
        print(f"CRITICAL ERROR during on-chain settlement: {e}")


def load_amm_addresses():
    """Loads the deployed AMM contract addresses from the JSON file."""
    try:
        path = os.path.join(os.path.dirname(__file__), "../../../smart-contracts/deployed-amm.json")
        with open(path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return None

def get_factory_contract(w3: Web3):
    """Loads and returns the BondLinkFactory contract instance."""
    addresses = load_amm_addresses()
    if not addresses:
        return None
    
    # You'll need the Factory ABI
    factory_abi_path = os.path.join(os.path.dirname(__file__), "../../../smart-contracts/artifacts/contracts/BondLinkFactory.sol/BondLinkFactory.json")
    with open(factory_abi_path, 'r') as f:
        artifact = json.load(f)
        factory_abi = artifact['abi']
        
    return w3.eth.contract(address=w3.to_checksum_address(addresses['factory']), abi=factory_abi)

def get_pair_contract(w3: Web3, pair_address: str):
    """Loads and returns a BondLinkPair contract instance."""
    pair_abi_path = os.path.join(os.path.dirname(__file__), "../../../smart-contracts/artifacts/contracts/BondLinkPair.sol/BondLinkPair.json")
    with open(pair_abi_path, 'r') as f:
        artifact = json.load(f)
        pair_abi = artifact['abi']
    
    return w3.eth.contract(address=w3.to_checksum_address(pair_address), abi=pair_abi)

# Add this function to backend/app/core/blockchain_utils.py

def create_liquidity_pool(w3: Web3, bond_token_address: str):
    """Calls the factory contract to create a new liquidity pool pair."""
    factory = get_factory_contract(w3)
    if not factory:
        raise ValueError("Factory contract instance could not be loaded.")

    addresses = load_amm_addresses()
    usdc_address = w3.to_checksum_address(addresses['usdc'])
    bond_token_address = w3.to_checksum_address(bond_token_address)

    print(f"Requesting factory to create pair for {bond_token_address} and {usdc_address}...")
    
    platform_owner = w3.to_checksum_address(w3.eth.accounts[0])
    tx_hash = factory.functions.createPair(bond_token_address, usdc_address).transact({'from': platform_owner})
    
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    # The new pair address is in the event logs, but a simpler way for this prototype
    # is to call getPair afterwards.
    new_pair_address = factory.functions.getPair(bond_token_address, usdc_address).call()
    
    print(f"✅ New pool created successfully! Pair Address: {new_pair_address}")
    return new_pair_address