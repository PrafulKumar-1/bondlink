import { defineStore } from 'pinia';
import api from '@/services/api';

export const useWatchlistStore = defineStore('watchlist', {
  state: () => ({
    watchlistBonds: [],
    watchedIsins: new Set(),
    isLoading: false,
  }),
  actions: {
    async fetchWatchlist() {
      this.isLoading = true;
      try {
        const response = await api.get('/watchlist/');
        this.watchlistBonds = response.data;
        this.watchedIsins = new Set(response.data.map(bond => bond.isin));
      } catch (error) {
        console.error("Failed to fetch watchlist:", error);
      } finally {
        this.isLoading = false;
      }
    },
    async addToWatchlist(isin) {
      if (this.watchedIsins.has(isin)) return;
      try {
        await api.post(`/watchlist/${isin}`);
        this.watchedIsins.add(isin);
        // Re-fetch to get the full bond object
        await this.fetchWatchlist();
      } catch (error) {
        console.error(`Failed to add ${isin} to watchlist:`, error);
      }
    },
    async removeFromWatchlist(isin) {
      if (!this.watchedIsins.has(isin)) return;
      try {
        await api.delete(`/watchlist/${isin}`);
        this.watchedIsins.delete(isin);
        this.watchlistBonds = this.watchlistBonds.filter(bond => bond.isin !== isin);
      } catch (error) {
        console.error(`Failed to remove ${isin} from watchlist:`, error);
      }
    },
    async toggleWatchlist(bond) {
        if (this.watchedIsins.has(bond.isin)) {
            await this.removeFromWatchlist(bond.isin);
        } else {
            await this.addToWatchlist(bond.isin);
        }
    }
  },
});