<template>
  <div class="profile-view">
    <!-- Cabecera del perfil -->
    <div class="profile-header">
      <img
        :src="useAuthStore.user?.avatar"
        :alt="useAuthStore.user?.name"
        class="profile-avatar"
      />
      <div class="profile-info">
        <h1>{{ useAuthStore.user?.name }}</h1>
        <p class="profile-email">{{ useAuthStore.user?.email }}</p>
      </div>
    </div>

    <!-- Pestañas de navegación -->
    <div class="tabs">
      <button
        :class="['tab', { active: activeTab === 'profile' }]"
        @click="activeTab = 'profile'"
      >
        Perfil
      </button>
      <button
        :class="['tab', { active: activeTab === 'reviews' }]"
        @click="changeTab('reviews')"
      >
        Mis Reseñas
      </button>
      <button
        :class="['tab', { active: activeTab === 'favorites' }]"
        @click="changeTab('favorites')"
      >
        Mis Favoritos
      </button>
    </div>

    <!-- Contenido de pestañas -->
    <div class="tab-content">
      <!-- Pestaña Perfil -->
      <div v-if="activeTab === 'profile'" class="profile-section">
        <h2>Información del Perfil</h2>
        <div class="info-card">
          <p><strong>Nombre:</strong> {{ useAuthStore.user?.name }}</p>
          <p><strong>Email:</strong> {{ useAuthStore.user?.email }}</p>
        </div>
      </div>

      <!-- Pestaña Mis Reseñas -->
      <div v-else-if="activeTab === 'reviews'">
        <ReviewsList
          :reviews="profileStore.reviews"
          :loading="profileStore.loadingReviews"
          :pagination="profileStore.reviewsPagination"
          @page-change="handleReviewsPageChange"
          @sort-change="handleReviewsSortChange"
          @delete-review="handleDeleteReview"
        />
      </div>

      <!-- Pestaña Mis Favoritos -->
      <div v-else-if="activeTab === 'favorites'">
        <FavoritesList
          :favorites="profileStore.favorites"
          :loading="profileStore.loadingFavorites"
          :pagination="profileStore.favoritesPagination"
          @page-change="handleFavoritesPageChange"
          @sort-change="handleFavoritesSortChange"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/modules/auth'
import { useProfileStore } from '@/stores/modules/profile.js'
import ReviewsList from '@/components/profile/ReviewsList.vue'
import FavoritesList from '@/components/profile/FavoritesList.vue'

const authStore = useAuthStore()
const profileStore = useProfileStore()
const activeTab = ref('profile')

onMounted(() => {
  // Cargar datos iniciales si el usuario está autenticado
  if (authStore.isLoggedIn) {
    profileStore.fetchReviews()
    profileStore.fetchFavorites()
  }
})

const changeTab = (tab) => {
  activeTab.value = tab

  // Cargar datos solo si no están cargados aún
  if (tab === 'reviews' && profileStore.reviews.length === 0) {
    profileStore.fetchReviews()
  } else if (tab === 'favorites' && profileStore.favorites.length === 0) {
    profileStore.fetchFavorites()
  }
}

const handleReviewsPageChange = (page) => {
  profileStore.fetchReviews(page)
}

const handleReviewsSortChange = (order) => {
  profileStore.reviewsSort = order
  profileStore.fetchReviews(1)
}

const handleFavoritesPageChange = (page) => {
  profileStore.fetchFavorites(page)
}

const handleFavoritesSortChange = (order) => {
  profileStore.favoritesSort = order
  profileStore.fetchFavorites(1)
}

const handleDeleteReview = async (reviewId) => {
  if (confirm('¿Estás seguro de que querés eliminar esta reseña?')) {
    await profileStore.deleteReview(reviewId)
  }
}
</script>

<style scoped>
.profile-view {
  max-width: 100%;
  padding: 1rem;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.5rem;
  background: #f8f9fa;
  border-radius: 8px;
  margin-bottom: 1.5rem;
}

.profile-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid #fff;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.profile-info h1 {
  margin: 0;
  font-size: 1.5rem;
  color: #333;
}

.profile-email {
  margin: 0.25rem 0 0 0;
  color: #666;
  font-size: 0.9rem;
}

.tabs {
  display: flex;
  gap: 0.5rem;
  border-bottom: 2px solid #e0e0e0;
  margin-bottom: 1.5rem;
  overflow-x: auto;
}

.tab {
  padding: 0.75rem 1rem;
  background: none;
  border: none;
  border-bottom: 3px solid transparent;
  cursor: pointer;
  font-size: 1rem;
  color: #666;
  transition: all 0.3s;
  white-space: nowrap;
}

.tab:hover {
  color: #333;
}

.tab.active {
  color: #007bff;
  border-bottom-color: #007bff;
  font-weight: 600;
}

.profile-section {
  padding: 1rem;
}

.profile-section h2 {
  font-size: 1.25rem;
  margin-bottom: 1rem;
  color: #333;
}

.info-card {
  background: #fff;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 1.5rem;
}

.info-card p {
  margin: 0.75rem 0;
  font-size: 1rem;
}

.info-card strong {
  color: #333;
  margin-right: 0.5rem;
}

/* Responsive Desktop */
@media (min-width: 768px) {
  .profile-view {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
  }

  .profile-avatar {
    width: 100px;
    height: 100px;
  }

  .profile-info h1 {
    font-size: 2rem;
  }

  .tabs {
    gap: 1rem;
  }

  .tab {
    padding: 1rem 1.5rem;
  }
}
</style>
