<template>
  <div class="open-orders-section">
    <h3>My Open Orders</h3>
    <div class="table-container" v-if="!ordersStore.isLoading && ordersStore.openOrders.length > 0">
      <table>
        <thead>
          <tr>
            <th>Date</th>
            <th>Bond ISIN</th>
            <th>Side</th>
            <th>Quantity</th>
            <th>Price</th>
            <th>Status</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="order in ordersStore.openOrders" :key="order.id">
            <td>{{ new Date(order.created_at).toLocaleString() }}</td>
            <td>{{ order.bond_isin }}</td>
            <td :class="order.side === 'BUY' ? 'text-success' : 'text-danger'">{{ order.side }}</td>
            <td>{{ order.quantity }}</td>
            <td>₹{{ order.price }}</td>
            <td>{{ order.status }}</td>
            <td>
              <button @click="ordersStore.cancelOrder(order.id)" class="btn btn-danger cancel-btn">
                Cancel
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else-if="ordersStore.isLoading">Loading open orders...</p>
    <p v-else>You have no open orders.</p>
  </div>
</template>

<script setup>
import { useOrdersStore } from '@/stores/orders';
import { onMounted } from 'vue';

const ordersStore = useOrdersStore();

onMounted(() => {
  ordersStore.fetchOpenOrders();
});
</script>

<style scoped>
h3 {
  color: var(--color-primary);
  margin-bottom: var(--spacing-unit);
}
.cancel-btn {
  padding: 5px 15px;
  font-size: 0.875rem;
}
</style>