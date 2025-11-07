// stores/user.js
import { defineStore } from 'pinia'
import { apiService } from "@/api.js";

// stores/user.js
export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
    isLoading: true,
  }),

  getters: {
    isLoggedIn: (state) => state.user !== null,
  },

  actions: {
    async checkAuth() {
      this.isLoading = true
      try {
        const response = await apiService.get('/api/auth/user')
        this.user = response.data
      } catch (error) {
        this.user = null
      } finally {
        this.isLoading = false
      }
    },
    
    async logoutUser() {
      try {
        await apiService.get('/api/auth/logout')
        this.user = null
      } catch (error) {
        console.error('Error al cerrar sesión:', error)
      }
    }
  }
})