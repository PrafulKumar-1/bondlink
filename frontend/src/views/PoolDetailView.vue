<template>
  <div class="pool-detail-view">
    <div class="header">
        <h1>Manage Liquidity</h1>
        <p v-if="bond" class="subtitle">{{ bond.bond_name }} / USDC Pool</p>
    </div>

    <div class="card-grid">
      <div class="card">
        <h3>Pool Stats (Real-Time)</h3>
        <ul v-if="!isLoading" class="stats-list">
          <li><span>Bond Token Reserves</span> <strong>{{ statsFormatted.reserveBondFormatted }}</strong></li>
          <li><span>USDC Reserves</span> <strong>{{ statsFormatted.reserveUsdcFormatted }}</strong></li>
          <li><span>Total LP Tokens</span> <strong>{{ statsFormatted.totalSupplyFormatted }}</strong></li>
        </ul>
        <p v-else>Loading stats...</p>
      </div>

      <div class="card">
        <h3>Your Balances</h3>
        <ul v-if="!isLoading" class="stats-list">
          <li><span>Your Bond Tokens</span> <strong>{{ userBalancesFormatted.bondFormatted }}</strong></li>
          <li><span>Your USDC</span> <strong>{{ userBalancesFormatted.usdcFormatted }}</strong></li>
        </ul>
        <p v-else>Loading balances...</p>
      </div>
    </div>

    <div class="card action-card">
      <h3>Add Liquidity</h3>
      <div class="form-grid">
        <div class="form-group">
            <label>Bond Token Amount</label>
            <input type="number" placeholder="0.0" v-model="amountBond" />
        </div>
        <div class="form-group">
            <label>USDC Amount</label>
            <input type="number" placeholder="0.0" v-model="amountUsdc" />
        </div>
      </div>

      <div class="button-group">
        <button @click="approve('bond')" :disabled="isProcessing || isLoading">1. Approve Bond Tokens</button>
        <button @click="approve('usdc')" :disabled="isProcessing || isLoading">2. Approve USDC</button>
        <button @click="addLiquidity" :disabled="isProcessing || isLoading">3. Add Liquidity</button>
      </div>

      <div v-if="txMessage" class="tx-status">
        <p>{{ txMessage }}</p>
        <a v-if="txHash" :href="`http://localhost:8545/tx/${txHash}`" target="_blank">View on Local Explorer</a>
      </div>
    </div>
  </div>
</template>

<script setup>
// Script remains unchanged
import { ref, onMounted, computed } from 'vue';
import { ethers } from 'ethers';
import api from '@/services/api';

import BondTokenABI from '@/abis/BondToken.json?raw';
import MockUSDCABI from '@/abis/MockUSDC.json?raw';

const props = defineProps({
  pairAddress: { type: String, required: true }
});

const isLoading = ref(true);
const isProcessing = ref(false);
const txMessage = ref('');
const txHash = ref('');

const stats = ref({ reserve0: '0', reserve1: '0', totalSupply: '0' });
const userBalances = ref({ bond: '0', usdc: '0' });
const bond = ref(null);
const bondDecimals = ref(2);
const usdcDecimals = ref(18);

const amountBond = ref('');
const amountUsdc = ref('');

let provider, signer;

const formatUnits = (value, decimals) => {
  if (!value || !decimals) return '0.0';
  return parseFloat(ethers.formatUnits(value, decimals)).toLocaleString('en-IN');
};

const statsFormatted = computed(() => ({
    reserveBondFormatted: formatUnits(stats.value.reserve0, bondDecimals.value),
    reserveUsdcFormatted: formatUnits(stats.value.reserve1, usdcDecimals.value),
    totalSupplyFormatted: formatUnits(stats.value.total_supply, 18),
}));
const userBalancesFormatted = computed(() => ({
    bondFormatted: formatUnits(userBalances.value.bond, bondDecimals.value),
    usdcFormatted: formatUnits(userBalances.value.usdc, usdcDecimals.value),
}));

async function initialize() {
  isLoading.value = true;
  txMessage.value = '';
  try {
    if (typeof window.ethereum === 'undefined') throw new Error("MetaMask is not installed.");
    provider = new ethers.BrowserProvider(window.ethereum);
    await provider.send("eth_requestAccounts", []);
    signer = await provider.getSigner();
    
    const [statsResponse, poolsResponse] = await Promise.all([
      api.get(`/pools/${props.pairAddress}/stats`),
      api.get('/pools/')
    ]);
    stats.value = statsResponse.data;

    const poolInfo = poolsResponse.data.find(p => p.pair_address.toLowerCase() === props.pairAddress.toLowerCase());
    if (!poolInfo) throw new Error("Pool information not found.");
    bond.value = poolInfo;
    
    const usdcAddress = '0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512';
    
    const bondTokenContract = new ethers.Contract(poolInfo.bond_token_address, JSON.parse(BondTokenABI).abi, signer);
    const usdcContract = new ethers.Contract(usdcAddress, JSON.parse(MockUSDCABI).abi, signer);

    const userAddress = await signer.getAddress();
    const [bondBalance, usdcBalance] = await Promise.all([
        bondTokenContract.balanceOf(userAddress),
        usdcContract.balanceOf(userAddress)
    ]);
    userBalances.value = { bond: bondBalance.toString(), usdc: usdcBalance.toString() };

  } catch (error) { txMessage.value = `Error: ${error.message}`; } 
  finally { isLoading.value = false; }
}

async function approve(tokenType) {
  if (isProcessing.value || isLoading.value) return;
  const amountStr = tokenType === 'bond' ? amountBond.value : amountUsdc.value;
  if (!amountStr || parseFloat(amountStr) <= 0) {
      txMessage.value = "Error: Amount must be greater than 0."; return;
  }
  if (!bond.value) { txMessage.value = "Error: Bond data not loaded."; return; }

  isProcessing.value = true;
  txMessage.value = `Requesting approval for ${tokenType.toUpperCase()}...`;
  try {
    let tokenContractAddress, decimals, abi;
    const usdcAddress = '0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512';
    
    if (tokenType === 'bond') {
      tokenContractAddress = bond.value.bond_token_address;
      decimals = bondDecimals.value;
      abi = JSON.parse(BondTokenABI).abi;
    } else {
      tokenContractAddress = usdcAddress;
      decimals = usdcDecimals.value;
      abi = JSON.parse(MockUSDCABI).abi;
    }
    
    const amount = ethers.parseUnits(amountStr.toString(), decimals);
    const tokenContract = new ethers.Contract(tokenContractAddress, abi, signer);
    
    const tx = await tokenContract.approve(props.pairAddress, amount);
    
    txMessage.value = 'Approval transaction sent. Waiting for confirmation...';
    txHash.value = tx.hash;
    await tx.wait();
    
    txMessage.value = `${tokenType.toUpperCase()} approved successfully!`;
  } catch (error) { txMessage.value = `Approval failed: ${error.reason || error.message}`; } 
  finally { isProcessing.value = false; }
}

async function addLiquidity() {
  alert("The `addLiquidity` function needs to be implemented.");
}

onMounted(initialize);
</script>

<style scoped>
.header { margin-bottom: calc(var(--spacing-unit) * 2); }
h1 { margin-bottom: 0.25rem; }
.subtitle { font-size: 1.1rem; color: var(--color-text-secondary); }
.card-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin-bottom: 1.5rem; }
.stats-list { list-style: none; }
.stats-list li { display: flex; justify-content: space-between; padding: 0.5rem 0; }
.stats-list li span { color: var(--color-text-secondary); }
.action-card h3 { color: var(--color-primary); }
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
.button-group { display: flex; flex-wrap: wrap; gap: 1rem; margin-top: 1.5rem; }
.button-group button { flex: 1; min-width: 200px; }
.tx-status { margin-top: 1.5rem; padding: 1rem; background-color: var(--color-background); border-radius: var(--border-radius); }
.tx-status a { font-weight: 600; }
</style>