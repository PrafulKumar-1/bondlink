// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

interface IERC1400 {
    function canTransfer(address to, uint256 value) external view returns (bool);
}

contract BondToken is ERC20, Ownable, IERC1400 {
    mapping(address => bool) private _kycVerified;
    string public bondISIN;

    constructor(
        string memory _name,
        string memory _symbol,
        string memory _isin,
        uint256 initialSupply
    ) ERC20(_name, _symbol) Ownable(msg.sender) { // <-- Change #1: Ownable now requires msg.sender
        bondISIN = _isin;
        if (initialSupply > 0) {
            _mint(owner(), initialSupply);
        }
    }

    function setKycStatus(address account, bool status) public onlyOwner {
        _kycVerified[account] = status;
    }

    function setMultipleKycStatuses(address[] calldata accounts, bool status) public onlyOwner {
        for (uint i = 0; i < accounts.length; i++) {
            _kycVerified[accounts[i]] = status;
        }
    }

    function isKycVerified(address account) public view returns (bool) {
        return _kycVerified[account];
    }

    function canTransfer(address to, uint256 value) public view override returns (bool) {
        return _kycVerified[msg.sender] && _kycVerified[to];
    }

    // Change #2: The function to override is now _update
    function _update(address from, address to, uint256 amount) internal virtual override {
        // Change #3: The super call is also to _update
        super._update(from, to, amount);

        if (from == address(0) || to == address(0)) {
            return; // Allow minting and burning
        }

        require(canTransfer(to, amount), "ERC1400: Transfer not allowed, KYC check failed");
    }

    function issue(address to, uint256 amount) public onlyOwner {
        require(isKycVerified(to), "Recipient must be KYC verified to receive tokens");
        _mint(to, amount);
    }
}