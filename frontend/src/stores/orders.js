import { defineStore } from 'pinia';
import api from '@/services/api';

export const useOrdersStore = defineStore('orders', {
  state: () => ({
    openOrders: [],
    isLoading: false,
  }),
  actions: {
    async fetchOpenOrders() {
      this.isLoading = true;
      try {
        const response = await api.get('/trading/orders/open');
        this.openOrders = response.data;
      } catch (error) {
        console.error("Failed to fetch open orders:", error);
      } finally {
        this.isLoading = false;
      }
    },
    async cancelOrder(orderId) {
      try {
        await api.delete(`/trading/orders/${orderId}`);
        // Remove the canceled order from the local list
        this.openOrders = this.openOrders.filter(order => order.id !== orderId);
      } catch (error) {
        console.error(`Failed to cancel order ${orderId}:`, error);
        alert(`Error: ${error.response?.data?.detail || 'Could not cancel order.'}`);
      }
    },
  },
});