<template>
  <div class="pools-view">
    <div class="header">
        <h1>Liquidity Pools</h1>
        <p class="subtitle">Provide liquidity to a bond/USDC pair to earn a share of trading fees.</p>
    </div>
    
    <div v-if="isLoading" class="loading-message card">
      <p>Loading available pools...</p>
    </div>

    <div v-else-if="pools.length > 0" class="pools-list">
      <div v-for="pool in pools" :key="pool.pair_address" class="pool-card card">
        <div class="pool-header">
          <span class="pool-icon">💧</span>
          <h3>{{ pool.bond_name }} / USDC</h3>
        </div>
        <div class="pool-details">
          <p><strong>ISIN:</strong> {{ pool.bond_isin }}</p>
          <p><strong>Pool Address:</strong> <span class="address">{{ pool.pair_address }}</span></p>
        </div>
        <router-link :to="`/pools/${pool.pair_address}`" class="btn manage-link">
          Manage Liquidity
        </router-link>
      </div>
    </div>

    <div v-else class="empty-state card">
      <p>No liquidity pools found.</p>
      <small>An administrator can create a new pool for a tokenized bond from the admin dashboard.</small>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '@/services/api';

const pools = ref([]);
const isLoading = ref(true);

async function fetchPools() {
  isLoading.value = true;
  try {
    const response = await api.get('/pools/');
    pools.value = response.data;
  } catch (error) {
    console.error("Failed to fetch pools:", error);
    pools.value = [];
  } finally {
    isLoading.value = false;
  }
}

onMounted(fetchPools);
</script>

<style scoped>
.header { margin-bottom: calc(var(--spacing-unit) * 2); }
h1 { margin-bottom: 0.25rem; }
.subtitle { color: var(--color-text-secondary); font-size: 1.1rem; }
.loading-message, .empty-state {
  text-align: center;
  padding: 3rem;
  background-color: var(--color-surface);
}
.pools-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 1.5rem;
}
.pool-card {
  display: flex;
  flex-direction: column;
}
.pool-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  border-bottom: 1px solid var(--color-border);
  padding-bottom: 1rem;
  margin-bottom: 1rem;
}
.pool-icon { font-size: 1.5rem; }
.pool-header h3 { margin: 0; }
.pool-details { flex-grow: 1; }
.pool-details p { margin: 0.5rem 0; font-size: 0.9em; }
.address {
  font-family: monospace;
  font-size: 0.85em;
  color: var(--color-text-secondary);
  word-break: break-all;
}
.manage-link {
  display: block;
  text-align: center;
  margin-top: 1rem;
  background-color: var(--color-accent);
}
.manage-link:hover {
  background-color: #004D40;
}
</style>