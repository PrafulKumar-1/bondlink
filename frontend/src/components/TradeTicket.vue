<template>
  <div class="trade-ticket card">
    <h3>Place Order for {{ bond.name }}</h3>
    <form @submit.prevent="submitOrder">
      <div class="form-group">
        <label>Side</label>
        <div class="side-selector">
          <button type="button" :class="{ active: side === 'BUY' }" @click="side = 'BUY'">Buy</button>
          <button type="button" :class="{ active: side === 'SELL' }" @click="side = 'SELL'">Sell</button>
        </div>
      </div>
      <div class="form-group">
        <label for="quantity">Quantity (Fractions)</label>
        <div v-if="side === 'SELL' && currentHolding" class="holding-info">
          <small>You own: {{ currentHolding.quantity.toLocaleString('en-IN') }}</small>
        </div>
        <input 
          id="quantity" 
          type="number" 
          v-model.number="quantity" 
          placeholder="e.g., 1000"
          :max="side === 'SELL' && currentHolding ? currentHolding.quantity : null" 
          required 
        />
      </div>
      <div class="form-group">
        <label for="price">Price (per Fraction)</label>
        <input id="price" type="number" step="0.01" v-model.number="price" placeholder="e.g., 1.02" required />
      </div>
      <div class="order-summary">
        <p>Estimated Total: <strong>₹{{ estimatedTotal.toLocaleString('en-IN', {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}</strong></p>
      </div>
      <button type="submit" :disabled="isLoading" class="submit-btn">
        {{ isLoading ? 'Submitting...' : 'Submit Order' }}
      </button>
      <p v-if="error" class="message error">{{ error }}</p>
      <p v-if="successMessage" class="message success">{{ successMessage }}</p>
    </form>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import api from '@/services/api';
import { useAuthStore } from '@/stores/auth';

const props = defineProps({
  bond: { type: Object, required: true }
});

const auth = useAuthStore();
const side = ref('BUY');
const quantity = ref(null);
const price = ref(null);
const isLoading = ref(false);
const error = ref('');
const successMessage = ref('');

const currentHolding = computed(() => {
  return auth.holdings.find(h => h.isin === props.bond.isin);
});

const estimatedTotal = computed(() => {
  return (quantity.value || 0) * (price.value || 0);
});

async function submitOrder() {
  isLoading.value = true;
  error.value = '';
  successMessage.value = '';

  if (side.value === 'SELL' && (!currentHolding.value || quantity.value > currentHolding.value.quantity)) {
    error.value = 'You cannot sell more than you currently own.';
    isLoading.value = false;
    return;
  }

  try {
    const orderData = {
      bond_isin: props.bond.isin,
      side: side.value,
      order_type: 'LIMIT',
      quantity: quantity.value,
      price: price.value
    };
    const response = await api.post('/trading/orders', orderData);
    successMessage.value = `Order submitted successfully! Status: ${response.data.status}`;
    
    auth.fetchPortfolio();
    auth.fetchHoldings();

    quantity.value = null;
    price.value = null;
  } catch (err) {
    error.value = err.response?.data?.detail || 'An error occurred while submitting the order.';
  } finally {
    isLoading.value = false;
  }
}
</script>

<style scoped>
.trade-ticket {
  background-color: var(--color-surface);
  box-shadow: var(--shadow-md);
}
h3 {
  margin-top: 0;
  color: var(--color-primary);
}
.side-selector {
  display: flex;
  border-radius: var(--border-radius);
  overflow: hidden;
  border: 1px solid var(--color-border);
}
.side-selector button {
  flex: 1;
  padding: 0.75rem;
  border: none;
  background-color: var(--color-surface);
  color: var(--color-text-secondary);
  cursor: pointer;
  border-radius: 0;
  font-weight: 600;
}
.side-selector button.active {
  color: white;
}
.side-selector button:first-child.active {
  background-color: var(--color-success);
}
.side-selector button:last-child.active {
  background-color: var(--color-danger);
}
.order-summary {
  margin: 1.5rem 0;
  padding: var(--spacing-unit);
  background-color: var(--color-background);
  border-radius: var(--border-radius);
  text-align: center;
}
.order-summary p {
  margin: 0;
  font-size: 1.1rem;
}
.submit-btn {
  width: 100%;
}
.message {
  margin-top: 1rem;
  padding: var(--spacing-unit);
  border-radius: var(--border-radius);
  text-align: center;
}
.error {
  color: var(--color-danger);
  background-color: #FFEBEE;
}
.success {
  color: var(--color-success);
  background-color: #E8F5E9;
}
.holding-info {
  font-size: 0.8em;
  color: var(--color-text-secondary);
  margin-bottom: 4px;
}
</style>