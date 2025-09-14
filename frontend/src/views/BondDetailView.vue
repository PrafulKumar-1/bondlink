<template>
  <div v-if="bondsStore.currentBondDetails && !bondsStore.isLoading" class="bond-detail-view">
    <div class="header">
      <h1>{{ bondsStore.currentBondDetails.name }}</h1>
      <h2 class="isin-code">{{ bondsStore.currentBondDetails.isin }}</h2>
    </div>

    <div class="details-grid">
      <div class="main-content">
        <div class="card chart-container">
          <h3>AI Price Prediction</h3>
          <BondPriceChart v-if="bondsStore.currentBondDetails.price_history.length > 0" :price-history="bondsStore.currentBondDetails.price_history" />
          <p v-else>No price history available.</p>
        </div>
        
        <div class="card">
          <h3>Credit Rating History</h3>
          <div class="table-container">
            <table v-if="bondsStore.currentBondDetails.rating_history.length > 0">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Rating</th>
                  <th>Agency</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="rating in bondsStore.currentBondDetails.rating_history" :key="rating.rating_date">
                  <td>{{ rating.rating_date }}</td>
                  <td>{{ rating.credit_rating }}</td>
                  <td>{{ rating.agency }}</td>
                </tr>
              </tbody>
            </table>
            <p v-else>No rating history available.</p>
          </div>
        </div>
      </div>

      <div class="sidebar">
        <div class="card bond-info">
          <h3>Bond Details</h3>
          <ul>
            <li>
              <span>Issuer</span>
              <strong>{{ bondsStore.currentBondDetails.issuer }}</strong>
            </li>
            <li>
              <span>Coupon Rate</span>
              <strong>{{ bondsStore.currentBondDetails.coupon_rate }}%</strong>
            </li>
            <li>
              <span>Maturity Date</span>
              <strong>{{ bondsStore.currentBondDetails.maturity_date }}</strong>
            </li>
            <li>
              <span>Face Value</span>
              <strong>₹{{ bondsStore.currentBondDetails.face_value.toLocaleString('en-IN') }}</strong>
            </li>
            <li>
              <span>Current Rating</span>
              <strong>{{ bondsStore.currentBondDetails.credit_rating }}</strong>
            </li>
          </ul>
        </div>
        <TradeTicket :bond="bondsStore.currentBondDetails" />
      </div>
    </div>
  </div>
  <div v-else class="loading">
    <p>Loading bond details...</p>
  </div>
</template>

<script setup>
import { onMounted } from 'vue';
import { useBondsStore } from '@/stores/bonds';
import TradeTicket from '@/components/TradeTicket.vue';
import BondPriceChart from '@/components/BondPriceChart.vue';
const props = defineProps({ isin: { type: String, required: true } });
const bondsStore = useBondsStore();
onMounted(async () => {
  await bondsStore.fetchBondDetails(props.isin);
});
</script>

<style scoped>
.header {
  margin-bottom: calc(var(--spacing-unit) * 2);
  border-bottom: 1px solid var(--color-border);
  padding-bottom: var(--spacing-unit);
}
.header h1 { margin: 0; }
.isin-code {
  margin: 0;
  font-size: 1.1rem;
  color: var(--color-text-secondary);
  font-family: monospace;
}
.details-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: calc(var(--spacing-unit) * 1.5);
  align-items: start;
}
@media (max-width: 992px) {
  .details-grid { grid-template-columns: 1fr; }
}
.sidebar {
    position: sticky;
    top: calc(var(--spacing-unit) * 1.5);
}
.bond-info ul { list-style: none; }
.bond-info li {
  display: flex;
  justify-content: space-between;
  padding: 0.75rem 0;
  border-bottom: 1px solid var(--color-background);
}
.bond-info li:last-child { border-bottom: none; }
.bond-info span { color: var(--color-text-secondary); }
.chart-container { height: 400px; margin-bottom: calc(var(--spacing-unit) * 1.5); }
.loading { text-align: center; padding: 4rem; }
</style>