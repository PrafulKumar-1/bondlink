<template>
  <div class="watchlist-section">
    <h3>My Watchlist</h3>
    <div class="table-container" v-if="!watchlistStore.isLoading && watchlistStore.watchlistBonds.length > 0">
      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Coupon</th>
            <th>Maturity</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="bond in watchlistStore.watchlistBonds" :key="bond.isin">
            <td>{{ bond.name }}</td>
            <td>{{ bond.coupon_rate }}%</td>
            <td>{{ bond.maturity_date }}</td>
            <td>
              <router-link :to="{ name: 'bond-detail', params: { isin: bond.isin } }" class="btn trade-link">
                Trade
              </router-link>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else-if="watchlistStore.isLoading">Loading watchlist...</p>
    <p v-else>Your watchlist is empty. Add bonds to watch them here.</p>
  </div>
</template>

<script setup>
import { useWatchlistStore } from '@/stores/watchlist';
import { onMounted } from 'vue';

const watchlistStore = useWatchlistStore();

onMounted(() => {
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
</style>