<template>
  <div class="profile-info-view">
    <!-- Cabecera del perfil -->
    <div class="profile-header">
      <img
        :src="authStore.user?.avatar"
        :alt="authStore.user?.name"
        class="profile-avatar"
      />
      <div class="profile-info">
        <h1>{{ authStore.user?.name }}</h1>
        <p class="profile-email">{{ authStore.user?.email }}</p>
      </div>
    </div>

    <!-- Información detallada -->
    <div class="profile-section">
      <h2>Información del Perfil</h2>
      <div class="info-card">
        <div class="info-row">
          <span class="info-label">Nombre:</span>
          <span class="info-value">{{ authStore.user?.name }}</span>
        </div>
        <div class="info-row">
          <span class="info-label">Email:</span>
          <span class="info-value">{{ authStore.user?.email }}</span>
        </div>
      </div>
    </div>

    <!-- Enlaces rápidos -->
    <div class="quick-links">
      <h3>Accesos rápidos</h3>
      <div class="links-grid">
        <router-link
          :to="{ name: 'profile-reviews' }"
          class="quick-link-card"
        >
          <span class="icon">✍️</span>
          <span class="link-title">Mis Reseñas</span>
          <span class="link-arrow">→</span>
        </router-link>

        <router-link
          :to="{ name: 'profile-favorites' }"
          class="quick-link-card"
        >
          <span class="icon">⭐</span>
          <span class="link-title">Mis Favoritos</span>
          <span class="link-arrow">→</span>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores'

const authStore = useAuthStore()
</script>

<style scoped>
.profile-info-view {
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

.profile-section {
  margin-bottom: 2rem;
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

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 0.75rem 0;
  border-bottom: 1px solid #f0f0f0;
}

.info-row:last-child {
  border-bottom: none;
}

.info-label {
  font-weight: 600;
  color: #555;
}

.info-value {
  color: #333;
}

.quick-links h3 {
  font-size: 1.1rem;
  margin-bottom: 1rem;
  color: #333;
}

.links-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 1rem;
}

.quick-link-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.25rem;
  background: #fff;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  text-decoration: none;
  color: #333;
  transition: all 0.3s;
}

.quick-link-card:hover {
  border-color: #007bff;
  box-shadow: 0 2px 8px rgba(0,123,255,0.1);
  transform: translateY(-2px);
}

.quick-link-card .icon {
  font-size: 2rem;
}

.quick-link-card .link-title {
  flex: 1;
  font-weight: 500;
  font-size: 1.05rem;
}

.quick-link-card .link-arrow {
  font-size: 1.5rem;
  color: #007bff;
}

/* Responsive Desktop */
@media (min-width: 768px) {
  .profile-info-view {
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

  .links-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
