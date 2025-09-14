import { defineStore } from 'pinia';
import api from '@/services/api';
import router from '@/router';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || null,
    user: null,
    portfolio: null,
    holdings: [],
  }),
  actions: {
    async login(credentials) {
      try {
        const response = await api.post('/auth/token', new URLSearchParams(credentials));
        this.token = response.data.access_token;
        localStorage.setItem('token', this.token);
        api.defaults.headers.common['Authorization'] = `Bearer ${this.token}`;
        await this.fetchUser();
        // The router push is now better handled in the component after successful login
      } catch (error) {
        console.error("Login failed in store:", error);
        // Re-throw the error to be caught in the component
        throw error;
      }
    },
    async fetchUser() {
      if (this.token) {
        try {
          const response = await api.get('/users/me');
          this.user = response.data;
        } catch (error) {
          console.error("Failed to fetch user:", error);
          this.logout();
        }
      }
    },
    logout() {
      this.token = null;
      this.user = null;
      this.portfolio = null;
      this.holdings = [];
      localStorage.removeItem('token');
      delete api.defaults.headers.common['Authorization'];
      router.push('/login');
    },
    async fetchPortfolio() {
        if (this.token) {
            try {
                const response = await api.get('/users/me/portfolio');
                this.portfolio = response.data;
            } catch (error) {
                console.error("Failed to fetch portfolio:", error);
                this.portfolio = null;
            }
        }
    },
    async fetchHoldings() {
      if (this.token) {
        try {
          const response = await api.get('/users/me/holdings');
          this.holdings = response.data;
        } catch (error) {
          console.error("Failed to fetch holdings:", error);
          this.holdings = [];
        }
      }
    },
  },
});