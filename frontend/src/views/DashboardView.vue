<template>
  <div class="dashboard">
    <div v-if="auth.user" class="header">
      <div>
        <h1>Welcome, {{ auth.user.email }}</h1>
        <p class="subtitle">Here's an overview of your account and the market.</p>
      </div>
      <div class="kyc-status card">
        <span>KYC Status:</span>
        <span :class="kycStatusClass" class="status-text">{{ auth.user.kyc_status }}</span>
      </div>
    </div>

    <div class="grid-layout">
      <PortfolioSummary />
      <MarketNews />
    </div>

    <div class="section-card card">
        <OpenOrders />
    </div>
    <div class="section-card card">
        <Watchlist />
    </div>
    <div class="section-card card">
        <MyHoldings />
    </div>
    <div class="section-card card">
        <BondList />
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue';
import { useAuthStore } from '@/stores/auth';
import PortfolioSummary from '@/components/PortfolioSummary.vue';
import MarketNews from '@/components/MarketNews.vue';
import BondList from '@/components/BondList.vue';
import MyHoldings from '@/components/MyHoldings.vue';
import Watchlist from '@/components/Watchlist.vue';
import OpenOrders from '@/components/OpenOrders.vue';
const auth = useAuthStore();
onMounted(() => {
  if (auth.user) {
    auth.fetchPortfolio();
  }
});
const kycStatusClass = computed(() => {
  if (!auth.user) return '';
  switch(auth.user.kyc_status) {
    case 'validated': return 'text-success';
    case 'pending': return 'text-warning';
    case 'rejected': return 'text-danger';
    default: return '';
  }
});
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: var(--spacing-unit);
  margin-bottom: calc(var(--spacing-unit) * 2);
}
h1 { margin-bottom: 0.25rem; }
.subtitle {
  font-size: 1.1rem;
  color: var(--color-text-secondary);
}
.kyc-status {
  padding: 0.75rem 1.25rem;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.status-text {
  text-transform: capitalize;
}
.grid-layout {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: calc(var(--spacing-unit) * 1.5);
  margin-bottom: calc(var(--spacing-unit) * 1.5);
}
.section-card {
  margin-bottom: calc(var(--spacing-unit) * 1.5);
}
</style>