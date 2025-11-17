<template>
  <div class="profile-favorites-view">
    <div class="favorites-header">
      <h2>Mis Sitios Favoritos</h2>
      <div class="sort-control">
        <label for="sort-favorites">Ordenar:</label>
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
    <div v-if="profileStore.loadingFavorites" class="loading">
      Cargando favoritos...
    </div>

    <!-- Empty state -->
    <div v-else-if="profileStore.favorites.length === 0" class="empty-state">
      <p>Aún no marcaste ningún sitio como favorito.</p>
    </div>

    <!-- Grid de SiteCards -->
    <div v-else class="sites-grid">
      <router-link
        v-for="site in adaptedFavorites"
        :key="site.id"
        :to="{ name: 'detail', params: { siteId: site.id } }"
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
        ← Anterior
      </button>

      <span class="pagination-info">
        Página {{ profileStore.favoritesPagination.current_page }}
        de {{ profileStore.favoritesPagination.total_pages }}
      </span>

      <button
        :disabled="profileStore.favoritesPagination.current_page === profileStore.favoritesPagination.total_pages"
        @click="handleFavoritesPageChange(profileStore.favoritesPagination.current_page + 1)"
        class="pagination-btn"
      >
        Siguiente →
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/modules/auth'
import { useProfileStore } from '@/stores/modules/profile'
import SiteCard from '@/components/card/SiteCard.vue'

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
    console.log('✅ Usuario logueado, cargando favoritos...')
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
  padding: 1rem;
}

.favorites-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.favorites-header h2 {
  margin: 0;
  font-size: 1.75rem;
  color: #333;
}

.sort-control {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.sort-control label {
  font-size: 0.9rem;
  color: #666;
}

.sort-control select {
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 0.9rem;
  cursor: pointer;
}

.loading, .empty-state {
  text-align: center;
  padding: 3rem 1rem;
  color: #666;
  font-size: 1.1rem;
}

.empty-state {
  background: #f8f9fa;
  border-radius: 8px;
}

.sites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.site-card-link {
  text-decoration: none;
  display: block;
  height: 100%;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  padding: 2rem 0;
}

.pagination-btn {
  padding: 0.5rem 1rem;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background 0.3s;
}

.pagination-btn:hover:not(:disabled) {
  background: #0056b3;
}

.pagination-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.pagination-info {
  color: #666;
  font-size: 0.9rem;
  font-weight: 500;
}

@media (min-width: 768px) {
  .profile-favorites-view {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
  }

  .sites-grid {
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  }
}
</style>
