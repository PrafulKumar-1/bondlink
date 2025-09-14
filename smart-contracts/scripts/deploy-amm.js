const hre = require("hardhat");
const fs = require("fs");
const path = require("path");

async function main() {
  // Deploy MockUSDC
  const MockUSDC = await hre.ethers.getContractFactory("MockUSDC");
  const usdc = await MockUSDC.deploy();
  await usdc.waitForDeployment(); // <-- Corrected line
  console.log(`MockUSDC deployed to: ${usdc.target}`);

  // Deploy the Factory
  const BondLinkFactory = await hre.ethers.getContractFactory("BondLinkFactory");
  const factory = await BondLinkFactory.deploy();
  await factory.waitForDeployment(); // <-- Corrected line
  console.log(`BondLinkFactory deployed to: ${factory.target}`);

  const addresses = {
    usdc: usdc.target, // <-- Use .target for the address in ethers v6
    factory: factory.target
  };
  
  const filePath = path.join(__dirname, "../deployed-amm.json");
  fs.writeFileSync(filePath, JSON.stringify(addresses, null, 2));
  console.log(`AMM contract addresses saved to ${filePath}`);
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});