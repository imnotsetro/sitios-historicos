// stores/user.js
import { defineStore } from 'pinia'
import axios from 'axios'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
  }),
  
  getters: {
    isLoggedIn: (state) => state.user !== null,
  },
  
  actions: {
    async checkAuth() {
      try {
        const response = await axios.get(import.meta.env.VITE_API_URL + '/api/user')
        this.user = response.data
      } catch (error) {
        this.user = null
      }
    },
    
    async logoutUser() {
      try {
        await axios.get(import.meta.env.VITE_API_URL + '/api/logout')
        this.user = null
      } catch (error) {
        console.error('Error al cerrar sesión:', error)
      }
    }
  }
})