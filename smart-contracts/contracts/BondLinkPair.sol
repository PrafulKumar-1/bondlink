// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";

contract BondLinkPair is ERC20 {
    address public factory;
    address public token0; // BondToken
    address public token1; // MockUSDC

    uint public reserve0;
    uint public reserve1;

    constructor() ERC20("BondLink-LP", "BLP") {}

    function initialize(address _token0, address _token1) external {
        // This function can only be called by the factory
        factory = msg.sender;
        token0 = _token0;
        token1 = _token1;
    }
    
    function getReserves() external view returns (uint112 _reserve0, uint112 _reserve1) {
        _reserve0 = uint112(reserve0);
        _reserve1 = uint112(reserve1);
    }
}