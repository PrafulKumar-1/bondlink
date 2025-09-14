<template>
  <div class="portfolio-summary card" v-if="auth.portfolio">
    <h3>Portfolio Summary</h3>
    <div class="summary-item">
      <span>Total Value</span>
      <strong class="total-value">₹{{ auth.portfolio.total_value.toLocaleString('en-IN', {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}</strong>
    </div>
    <div class="summary-item">
      <span>Day's Gain/Loss</span> 
      <strong :class="gainLossClass">
        {{ gainLossPrefix }}₹{{ Math.abs(auth.portfolio.days_gain_loss).toLocaleString('en-IN', {minimumFractionDigits: 2, maximumFractionDigits: 2}) }} 
        ({{ auth.portfolio.days_gain_loss_percent.toFixed(2) }}%)
      </strong>
    </div>
  </div>
  <div class="portfolio-summary card" v-else>
      <h3>Portfolio Summary</h3>
      <p>Loading portfolio...</p>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth';
import { computed } from 'vue';

const auth = useAuthStore();

const gainLossClass = computed(() => {
  if (!auth.portfolio) return 'text-neutral';
  return auth.portfolio.days_gain_loss >= 0 ? 'text-success' : 'text-danger';
});

const gainLossPrefix = computed(() => {
    if (!auth.portfolio || auth.portfolio.days_gain_loss === 0) return '';
    return auth.portfolio.days_gain_loss > 0 ? '+' : '-';
});
</script>

<style scoped>
h3 {
  color: var(--color-primary);
  margin-top: 0;
  border-bottom: 1px solid var(--color-border);
  padding-bottom: 0.5rem;
}
.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-unit) 0;
  font-size: 1.1rem;
}
.summary-item span {
  color: var(--color-text-secondary);
}
.total-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--color-text-primary);
}
</style>