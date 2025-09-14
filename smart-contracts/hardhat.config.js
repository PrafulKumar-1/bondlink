require("@nomicfoundation/hardhat-toolbox");

/** @type import('hardhat/config').HardhatUserConfig */
module.exports = {
  solidity: "0.8.20",
  networks: {
    hardhat: {
      chainId: 1337, // Standard for local Hardhat nodes
    },
    // Example for Polygon mainnet (add private key and RPC URL to.env file)
    // polygon: {
    //   url: process.env.POLYGON_RPC_URL,
    //   accounts:
    // }
  },
};