<template>
  <div class="bond-list">
    <h3>Available Bonds</h3>
    <div v-if="bondsStore.isLoading">Loading...</div>
    <div v-else class="table-container">
      <table>
        <thead>
          <tr>
            <th>Watch</th>
            <th>ISIN</th>
            <th>Name</th>
            <th>Coupon</th>
            <th>Maturity</th>
            <th>Rating</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="bond in bondsStore.bonds" :key="bond.isin">
            <td>
              <button @click="watchlistStore.toggleWatchlist(bond)" class="star-btn">
                {{ watchlistStore.watchedIsins.has(bond.isin) ? '★' : '☆' }}
              </button>
            </td>
            <td>{{ bond.isin }}</td>
            <td>{{ bond.name }}</td>
            <td>{{ bond.coupon_rate }}%</td>
            <td>{{ bond.maturity_date }}</td>
            <td>{{ bond.credit_rating }}</td>
            <td>
              <router-link :to="{ name: 'bond-detail', params: { isin: bond.isin } }" class="btn trade-link">Trade</router-link>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue';
import { useBondsStore } from '@/stores/bonds';
import { useWatchlistStore } from '@/stores/watchlist';

const bondsStore = useBondsStore();
const watchlistStore = useWatchlistStore();

onMounted(() => {
  bondsStore.fetchBonds();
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