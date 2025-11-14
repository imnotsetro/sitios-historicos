import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiService } from "@/api.js";

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const isLoading = ref(true)
  const isLoggedIn = computed(() => user.value !== null)

  async function check() {
    isLoading.value = true
    try {
      const response = await apiService.get('/api/auth/user')
      user.value = response.data
    } catch (error) {
      user.value = null
    } finally {
      isLoading.value = false
    }
  }

  async function logout() {
    try {
      await apiService.get('/api/auth/logout')
      user.value = null

      // Limpiar otros stores
      const { useProfileStore } = await import('./profile')
      const profileStore = useProfileStore()
      profileStore.clearProfile()
    } catch (error) {
      console.error('Error al cerrar sesión:', error)
    }
  }

  return {
    user,
    isLoading,
    isLoggedIn,
    check,
    logout
  }
})
