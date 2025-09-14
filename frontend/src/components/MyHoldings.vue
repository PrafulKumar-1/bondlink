<template>
  <div class="holdings-list">
    <h3>My Bond Holdings</h3>
    <div class="table-container" v-if="auth.holdings.length > 0">
      <table>
        <thead>
          <tr>
            <th>Watch</th>
            <th>Name</th>
            <th>Quantity Held</th>
            <th>Coupon</th>
            <th>Maturity</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="holding in auth.holdings" :key="holding.isin">
            <td>
              <button @click="watchlistStore.toggleWatchlist(holding)" class="star-btn">
                {{ watchlistStore.watchedIsins.has(holding.isin) ? '★' : '☆' }}
              </button>
            </td>
            <td>{{ holding.name }}</td>
            <td>{{ holding.quantity.toLocaleString('en-IN') }}</td>
            <td>{{ holding.coupon_rate }}%</td>
            <td>{{ holding.maturity_date }}</td>
            <td>
              <router-link :to="{ name: 'bond-detail', params: { isin: holding.isin } }" class="btn trade-link">
                Trade
              </router-link>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else>You do not currently hold any bonds.</p>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth';
import { useWatchlistStore } from '@/stores/watchlist';
import { onMounted } from 'vue';

const auth = useAuthStore();
const watchlistStore = useWatchlistStore();

onMounted(() => {
  auth.fetchHoldings();
  watchlistStore.fetchWatchlist();
});
</script>

<style scoped>
h3 {
  color: var(--color-primary);
  margin-bottom: var(--spacing-unit);
}
.trade-link {
  padding: 5px 15px;
  font-size: 0.875rem;
  background-color: var(--color-accent);
}
.trade-link:hover {
  background-color: #004D40;
}
.star-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 1.5em;
  color: var(--color-warning);
  padding: 0;
}
</style>