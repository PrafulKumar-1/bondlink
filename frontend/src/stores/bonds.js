import { defineStore } from 'pinia';
import api from '@/services/api';

export const useBondsStore = defineStore('bonds', {
  state: () => ({
    bonds: [],
    currentBondDetails: null, // Changed from currentBond
    isLoading: false,
  }),
  actions: {
    async fetchBonds() {
      this.isLoading = true;
      try {
        const response = await api.get('/bonds/');
        this.bonds = response.data;
      } catch (error) {
        console.error("Failed to fetch bonds:", error);
      } finally {
        this.isLoading = false;
      }
    },
    async fetchBondDetails(isin) {
      this.isLoading = true;
      this.currentBondDetails = null;
      try {
        const response = await api.get(`/bonds/${isin}/details`);
        this.currentBondDetails = response.data;
      } catch (error) {
        console.error(`Failed to fetch details for bond ${isin}:`, error);
      } finally {
        this.isLoading = false;
      }
    },
  },
});