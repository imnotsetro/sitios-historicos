<template>
  <div class="profile-favorites-view">
    <!-- Header -->
    <div class="favorites-header">
      <div class="header-content">
        <div class="title-section">
          <font-awesome-icon icon="heart" class="text-red-500" />
          <h2>Mis Sitios Favoritos</h2>
        </div>
      </div>

      <div class="sort-control">
        <label for="sort-favorites">
          <font-awesome-icon icon="sort" class="text-blue-500" />
          Ordenar:
        </label>
        <select
          id="sort-favorites"
          v-model="profileStore.favoritesSort"
          @change="handleFavoritesSortChange"
        >
          <option value="desc">Más recientes</option>
          <option value="asc">Más antiguos</option>
        </select>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="profileStore.loadingFavorites" class="loading-state">
      <div class="loading-spinner"></div>
      <p>Cargando tus favoritos...</p>
    </div>

    <!-- Empty state -->
    <div v-else-if="profileStore.favorites.length === 0" class="empty-state">
      <div class="empty-content">
        <font-awesome-icon icon="heart-broken" />
        <h3>No hay favoritos aún</h3>
        <p>Empieza a explorar y guarda los sitios históricos que más te interesen</p>
        <router-link to="/sites" class="explore-btn">
          <font-awesome-icon icon="compass" />
          Explorar sitios
        </router-link>
      </div>
    </div>

    <!-- Grid de SiteCards -->
    <div v-else class="sites-grid">
      <router-link
        v-for="site in adaptedFavorites"
        :key="site.id"
        :to="{ name: 'show', params: { siteId: site.id } }"
        class="site-card-link"
      >
        <SiteCard
          :id="site.id"
          :name="site.name"
          :image="site.image"
          :city="site.city"
          :province="site.province"
          :status="site.conservation_status"
          :tags="site.tags"
        />
      </router-link>
    </div>

    <!-- Paginación -->
    <div
      v-if="profileStore.favoritesPagination.total_pages > 1"
      class="pagination"
    >
      <button
        :disabled="profileStore.favoritesPagination.current_page === 1"
        @click="handleFavoritesPageChange(profileStore.favoritesPagination.current_page - 1)"
        class="pagination-btn"
      >
        <font-awesome-icon icon="chevron-left" />
        Anterior
      </button>

      <div class="pagination-pages">
        <span class="current-page">{{ profileStore.favoritesPagination.current_page }}</span>
        <span class="separator">/</span>
        <span class="total-pages">{{ profileStore.favoritesPagination.total_pages }}</span>
      </div>

      <button
        :disabled="profileStore.favoritesPagination.current_page === profileStore.favoritesPagination.total_pages"
        @click="handleFavoritesPageChange(profileStore.favoritesPagination.current_page + 1)"
        class="pagination-btn"
      >
        Siguiente
        <font-awesome-icon icon="chevron-right" />
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/modules/auth'
import { useProfileStore } from '@/stores/modules/profile'
import SiteCard from '@/components/card/SiteCard.vue'
import {FontAwesomeIcon} from "@fortawesome/vue-fontawesome";

const authStore = useAuthStore()
const profileStore = useProfileStore()

// Adaptar los datos para que funcionen con SiteCard
const adaptedFavorites = computed(() => {
  return profileStore.favorites.map(site => ({
    ...site,
    // Extraer la URL de la imagen de portada o usar placeholder
    image: site.cover?.url || site.images?.[0]?.url || '/placeholder.jpg'
  }))
})

onMounted(async () => {
  if (authStore.isLoggedIn) {
    console.log('Usuario logueado, cargando favoritos...')
    if (profileStore.favorites.length === 0) {
      await profileStore.fetchFavorites()
    }
  }
})

const handleFavoritesPageChange = (page) => {
  profileStore.fetchFavorites(page)
}

const handleFavoritesSortChange = () => {
  profileStore.fetchFavorites(1)
}
</script>

<style scoped>
.profile-favorites-view {
  max-width: 100%;
  padding: 1.5rem;
  min-height: 100vh;
  background: linear-gradient(to bottom, #f8f9fa 0%, #ffffff 100%);
}

/* Header */
.favorites-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2.5rem;
  padding-bottom: 1.5rem;
  border-bottom: 2px solid #e9ecef;
  flex-wrap: wrap;
  gap: 1.5rem;
}

.header-content {
  flex: 1;
  min-width: 200px;
}

.title-section {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.5rem;
}

.title-section i {
  font-size: 1.75rem;
}

.favorites-header h2 {
  margin: 0;
  font-size: 2rem;
  font-weight: 700;
  color: #1a1a1a;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.subtitle {
  color: #6c757d;
  font-size: 0.95rem;
  margin: 0;
  font-weight: 500;
}

/* Sort Control */
.sort-control {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  background: white;
  padding: 0.75rem 1.25rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: box-shadow 0.3s ease;
}

.sort-control:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.sort-control label {
  font-size: 0.9rem;
  color: #495057;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  white-space: nowrap;
}

.sort-control i {
  color: #667eea;
}

.sort-control select {
  padding: 0.5rem 2.5rem 0.5rem 1rem;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  background: white;
  color: #495057;
  transition: all 0.3s ease;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23667eea' d='M6 9L1 4h10z'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 0.75rem center;
}

.sort-control select:hover {
  border-color: #667eea;
}

.sort-control select:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* Loading State */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 5rem 2rem;
  gap: 1.5rem;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f3f4f6;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-state p {
  color: #6c757d;
  font-size: 1.1rem;
  font-weight: 500;
}

/* Empty State */
.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 4rem 2rem;
  min-height: 400px;
}

.empty-content {
  text-align: center;
  max-width: 400px;
}

.empty-content i {
  font-size: 5rem;
  color: #dee2e6;
  margin-bottom: 1.5rem;
  display: block;
}

.empty-content h3 {
  font-size: 1.75rem;
  font-weight: 700;
  color: #495057;
  margin: 0 0 1rem 0;
}

.empty-content p {
  font-size: 1.05rem;
  color: #6c757d;
  margin: 0 0 2rem 0;
  line-height: 1.6;
}

.explore-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.875rem 2rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  text-decoration: none;
  border-radius: 12px;
  font-weight: 600;
  font-size: 1rem;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.explore-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.explore-btn i {
  font-size: 1.1rem;
}

/* Grid */
.sites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
  margin-bottom: 3rem;
}

.site-card-link {
  text-decoration: none;
  display: block;
  height: 100%;
}

/* Pagination */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1.5rem;
  padding: 2.5rem 0;
}

.pagination-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  background: white;
  color: #667eea;
  border: 2px solid #667eea;
  border-radius: 10px;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 600;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.pagination-btn:hover:not(:disabled) {
  background: #667eea;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.pagination-btn:disabled {
  background: #f8f9fa;
  color: #adb5bd;
  border-color: #dee2e6;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.pagination-pages {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: white;
  padding: 0.75rem 1.5rem;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  font-weight: 600;
}

.current-page {
  color: #667eea;
  font-size: 1.1rem;
}

.separator {
  color: #dee2e6;
  font-size: 1rem;
}

.total-pages {
  color: #6c757d;
  font-size: 1rem;
}

/* Responsive */
@media (max-width: 768px) {
  .profile-favorites-view {
    padding: 1rem;
  }

  .favorites-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .favorites-header h2 {
    font-size: 1.5rem;
  }

  .title-section i {
    font-size: 1.5rem;
  }

  .sort-control {
    width: 100%;
    justify-content: space-between;
  }

  .sort-control select {
    flex: 1;
    max-width: 200px;
  }

  .sites-grid {
    grid-template-columns: 1fr;
    gap: 1.25rem;
  }

  .pagination {
    flex-wrap: wrap;
    gap: 1rem;
  }

  .pagination-btn {
    padding: 0.625rem 1.25rem;
    font-size: 0.875rem;
  }

  .empty-content i {
    font-size: 4rem;
  }

  .empty-content h3 {
    font-size: 1.5rem;
  }
}

@media (min-width: 769px) and (max-width: 1024px) {
  .sites-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1025px) {
  .profile-favorites-view {
    max-width: 1400px;
    margin: 0 auto;
    padding: 2.5rem;
  }

  .sites-grid {
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 2rem;
  }
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
  .profile-favorites-view {
    background: linear-gradient(to bottom, #1a1d29 0%, #0f1117 100%);
  }

  .favorites-header {
    border-bottom-color: #2d3748;
  }

  .favorites-header h2 {
    background: linear-gradient(135deg, #818cf8 0%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }

  .subtitle {
    color: #9ca3af;
  }

  .sort-control {
    background: #1f2937;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  }

  .sort-control:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
  }

  .sort-control label {
    color: #e5e7eb;
  }

  .sort-control i {
    color: #818cf8;
  }

  .sort-control select {
    background: #374151;
    color: #e5e7eb;
    border-color: #4b5563;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23818cf8' d='M6 9L1 4h10z'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 0.75rem center;
  }

  .sort-control select:hover {
    border-color: #818cf8;
  }

  .sort-control select:focus {
    border-color: #818cf8;
    box-shadow: 0 0 0 3px rgba(129, 140, 248, 0.2);
  }

  .loading-spinner {
    border-color: #374151;
    border-top-color: #818cf8;
  }

  .loading-state p {
    color: #9ca3af;
  }

  .empty-content i {
    color: #4b5563;
  }

  .empty-content h3 {
    color: #e5e7eb;
  }

  .empty-content p {
    color: #9ca3af;
  }

  .explore-btn {
    background: linear-gradient(135deg, #818cf8 0%, #a78bfa 100%);
    box-shadow: 0 4px 12px rgba(129, 140, 248, 0.3);
  }

  .explore-btn:hover {
    box-shadow: 0 6px 16px rgba(129, 140, 248, 0.4);
  }

  .pagination-btn {
    background: #1f2937;
    color: #818cf8;
    border-color: #818cf8;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  }

  .pagination-btn:hover:not(:disabled) {
    background: #818cf8;
    box-shadow: 0 4px 12px rgba(129, 140, 248, 0.3);
  }

  .pagination-btn:disabled {
    background: #374151;
    color: #6b7280;
    border-color: #4b5563;
  }

  .pagination-pages {
    background: #1f2937;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  }

  .current-page {
    color: #818cf8;
  }

  .separator {
    color: #4b5563;
  }

  .total-pages {
    color: #9ca3af;
  }
}
</style>
