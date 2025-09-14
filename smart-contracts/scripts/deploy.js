const hre = require("hardhat");
const fs = require("fs"); // Import the Node.js file system module

async function main() {
  // 1. Read the bond configuration file
  const bondsConfig = JSON.parse(fs.readFileSync("./bonds.config.json", "utf8"));
  
  const deployedContracts = {};
  const BondToken = await hre.ethers.getContractFactory("BondToken");

  console.log(`Found ${bondsConfig.length} bonds to deploy...`);

  // 2. Loop through each bond and deploy it
  for (const bond of bondsConfig) {
    console.log(`\nDeploying token for: ${bond.name} (${bond.symbol})`);

    const initialSupply = hre.ethers.utils.parseUnits(bond.initialSupply, bond.decimals);

    const bondToken = await BondToken.deploy(
      bond.name,
      bond.symbol,
      bond.isin,
      initialSupply
    );

    await bondToken.deployed();

    console.log(`-> Deployed '${bond.symbol}' to: ${bondToken.address}`);

    // Store the deployment information
    deployedContracts[bond.symbol] = {
      name: bond.name,
      isin: bond.isin,
      address: bondToken.address
    };
  }

  // 3. Save the deployed contract addresses to a new file
  fs.writeFileSync(
    "./deployed-contracts.json",
    JSON.stringify(deployedContracts, null, 2)
  );

  console.log("\n✅ Deployment complete! Contract addresses saved to deployed-contracts.json");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});