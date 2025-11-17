<template>
  <div class="favorites-list">
    <div class="list-header">
      <h2>Mis Sitios Favoritos</h2>
      <div class="sort-control">
        <label for="sort-favorites">Ordenar:</label>
        <select
          id="sort-favorites"
          :value="currentSort"
          @change="$emit('sort-change', $event.target.value)"
        >
          <option value="desc">Más recientes</option>
          <option value="asc">Más antiguos</option>
        </select>
      </div>
    </div>

    <!-- Loading state -->
    <div v-if="loading" class="loading">
      Cargando favoritos...
    </div>

    <!-- Empty state -->
    <div v-else-if="favorites.length === 0" class="empty-state">
      <p>Aún no marcaste ningún sitio como favorito.</p>
    </div>

    <!-- Lista de favoritos -->
    <div v-else class="favorites-container">
      <div
        v-for="favorite in favorites"
        :key="favorite.id"
        class="favorite-card"
      >
        <div class="favorite-image">
          <img
            v-if="favorite.image_url"
            :src="favorite.image_url"
            :alt="favorite.name"
          />
          <div v-else class="no-image">
            📍
          </div>
        </div>

        <div class="favorite-content">
          <h3 class="favorite-name">{{ favorite.name }}</h3>

          <p v-if="favorite.address" class="favorite-address">
            📍 {{ favorite.address }}
          </p>

          <p v-if="favorite.description" class="favorite-description">
            {{ truncateText(favorite.description, 120) }}
          </p>

          <div class="favorite-meta">
            <span v-if="favorite.rating" class="favorite-rating">
              ⭐ {{ favorite.rating.toFixed(1) }}
            </span>
            <span v-if="favorite.created_at" class="favorite-date">
              Agregado: {{ formatDate(favorite.created_at) }}
            </span>
          </div>

          <div class="favorite-actions">
            <router-link
              :to="{ name: 'detail', params: { siteId: favorite.id } }"
              class="view-btn"
            >
              Ver detalles
            </router-link>
          </div>
        </div>
      </div>

      <!-- Paginación -->
      <div v-if="pagination.total_pages > 1" class="pagination">
        <button
          :disabled="pagination.current_page === 1"
          @click="$emit('page-change', pagination.current_page - 1)"
          class="pagination-btn"
        >
          ← Anterior
        </button>

        <span class="pagination-info">
          Página {{ pagination.current_page }} de {{ pagination.total_pages }}
        </span>

        <button
          :disabled="pagination.current_page === pagination.total_pages"
          @click="$emit('page-change', pagination.current_page + 1)"
          class="pagination-btn"
        >
          Siguiente →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  favorites: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  },
  pagination: {
    type: Object,
    default: () => ({
      current_page: 1,
      total_pages: 1,
      total_items: 0,
      per_page: 25
    })
  }
})

defineEmits(['page-change', 'sort-change'])

const currentSort = computed(() => {
  return props.pagination.sort || 'desc'
})

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('es-AR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const truncateText = (text, maxLength = 120) => {
  if (!text || text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}
</script>

<style scoped>
.favorites-list {
  padding: 1rem;
}

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.list-header h2 {
  margin: 0;
  font-size: 1.5rem;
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

.favorites-container {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.favorite-card {
  display: flex;
  gap: 1rem;
  background: #fff;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  overflow: hidden;
  transition: box-shadow 0.3s;
}

.favorite-card:hover {
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.favorite-image {
  flex-shrink: 0;
  width: 120px;
  height: 120px;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.favorite-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-image {
  font-size: 3rem;
  color: #ccc;
}

.favorite-content {
  flex: 1;
  padding: 1rem 1rem 1rem 0;
  display: flex;
  flex-direction: column;
}

.favorite-name {
  margin: 0 0 0.5rem 0;
  font-size: 1.1rem;
  color: #333;
}

.favorite-address {
  margin: 0 0 0.5rem 0;
  color: #666;
  font-size: 0.85rem;
}

.favorite-description {
  margin: 0 0 0.75rem 0;
  color: #555;
  font-size: 0.9rem;
  line-height: 1.5;
}

.favorite-meta {
  display: flex;
  gap: 1rem;
  align-items: center;
  margin-bottom: 0.75rem;
  flex-wrap: wrap;
}

.favorite-rating {
  color: #666;
  font-size: 0.9rem;
  font-weight: 600;
}

.favorite-date {
  color: #999;
  font-size: 0.85rem;
}

.favorite-actions {
  margin-top: auto;
}

.view-btn {
  display: inline-block;
  padding: 0.5rem 1rem;
  background: #007bff;
  color: white;
  text-decoration: none;
  border-radius: 4px;
  font-size: 0.9rem;
  transition: background 0.3s;
}

.view-btn:hover {
  background: #0056b3;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
  padding: 1rem;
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
}

/* Mobile adjustments */
@media (max-width: 576px) {
  .favorite-card {
    flex-direction: column;
  }

  .favorite-image {
    width: 100%;
    height: 160px;
  }

  .favorite-content {
    padding: 1rem;
  }
}

/* Desktop */
@media (min-width: 768px) {
  .favorites-container {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: 1.5rem;
  }

  .favorite-card {
    flex-direction: column;
  }

  .favorite-image {
    width: 100%;
    height: 200px;
  }

  .favorite-content {
    padding: 1.25rem;
  }
}
</style>
