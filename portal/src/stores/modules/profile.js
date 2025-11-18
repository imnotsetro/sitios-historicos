import { defineStore } from 'pinia'
import { apiService } from '@/api.js'

export const useProfileStore = defineStore('profile', {
  state: () => ({
    // Reseñas
    reviews: [],
    loadingReviews: false,
    reviewsPagination: {
      current_page: 1,
      total_pages: 1,
      total_items: 0,
      per_page: 25
    },
    reviewsSort: 'desc', // 'asc' o 'desc'

    // Favoritos
    favorites: [],
    loadingFavorites: false,
    favoritesPagination: {
      current_page: 1,
      total_pages: 1,
      total_items: 0,
      per_page: 25
    },
    favoritesSort: 'desc', // 'asc' o 'desc'

    // Mensajes
    message: null,
    messageType: null // 'success', 'error', 'info'
  }),

  actions: {
    /**
     * Obtener reseñas del usuario
     */
    async fetchReviews(page = 1) {
      this.loadingReviews = true
      this.message = null

      try {
        const response = await apiService.get('/api/reviews', {
          params: {
            page,
            per_page: 25,
            sort: this.reviewsSort
          }
        })

        this.reviews = response.data.reviews || []
        this.reviewsPagination = { //Adapto a estructura del back
          current_page: response.data.page || 1, // 'page' en lugar de 'current_page'
          total_pages: response.data.total_pages || 1,
          total_items: response.data.total || 0, // 'total' en lugar de 'total_items'
          per_page: response.data.per_page || 25,
          sort: this.reviewsSort
        }
      } catch (error) {
        console.error('Error al cargar reseñas:', error)
        this.showMessage('Error al cargar las reseñas', 'error')
        this.reviews = []
      } finally {
        this.loadingReviews = false
      }
    },

    /**
     * Obtener sitios favoritos del usuario
     */
    async fetchFavorites(page = 1) {
      this.loadingFavorites = true
      this.message = null

      try {
        const response = await apiService.get('/api/favorites', {
          params: {
            page,
            per_page: 25,
            order_direction: this.favoritesSort
          }
        })

        // Adaptado a la estructura que devuelve el backend
        this.favorites = response.data.sites || []
        this.favoritesPagination = {
          current_page: response.data.page || 1, // 'page' en lugar de 'current_page'
          total_pages: response.data.total_pages || 1,
          total_items: response.data.total || 0, // 'total' en lugar de 'total_items'
          per_page: response.data.per_page || 25
        }
      } catch (error) {
        console.error('Error al cargar favoritos:', error)
        this.showMessage('Error al cargar los favoritos', 'error')
        this.favorites = []
      } finally {
        this.loadingFavorites = false
      }
    },

    /**
     * Mostrar mensaje temporal
     */
    showMessage(text, type = 'info') {
      this.message = text
      this.messageType = type

      // Limpiar mensaje después de 5 segundos
      setTimeout(() => {
        this.message = null
        this.messageType = null
      }, 5000)
    },

    /**
     * Limpiar datos del store (al cerrar sesión)
     */
    clearProfile() {
      this.reviews = []
      this.favorites = []
      this.reviewsPagination = {
        current_page: 1,
        total_pages: 1,
        total_items: 0,
        per_page: 25
      }
      this.favoritesPagination = {
        current_page: 1,
        total_pages: 1,
        total_items: 0,
        per_page: 25
      }
      this.message = null
      this.messageType = null
    }
  }
})
