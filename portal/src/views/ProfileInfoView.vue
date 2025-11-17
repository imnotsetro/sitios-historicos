<template>
  <div class="min-h-dvh profile-container">
    <!-- Header con diseño moderno -->
    <div class="profile-hero">
      <div class="hero-background"></div>
      <div class="hero-content">
        <div class="avatar-wrapper">
          <img
            :src="authStore.user?.avatar"
            :alt="authStore.user?.name"
            class="avatar-image"
          />
          <div class="avatar-ring"></div>
        </div>
      </div>
    </div>

    <!-- Contenedor de información -->
    <div class="content-wrapper">
      <!-- Card de información -->
      <div class="info-card-modern">
        <div class="card-header">
          <h2 class="card-title">Información Personal</h2>
          <div class="decorative-line"></div>
        </div>

        <div class="info-grid">
          <div class="info-item">
            <div class="info-icon">
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                <circle cx="12" cy="7" r="4"></circle>
              </svg>
            </div>
            <div class="info-content">
              <span class="info-label">Nombre completo</span>
              <span class="info-value">{{ authStore.user?.name }}</span>
            </div>
          </div>

          <div class="info-item">
            <div class="info-icon">
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect width="20" height="16" x="2" y="4" rx="2"></rect>
                <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"></path>
              </svg>
            </div>
            <div class="info-content">
              <span class="info-label">Correo electrónico</span>
              <span class="info-value">{{ authStore.user?.email }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores'

const authStore = useAuthStore()
</script>

<style scoped>
.profile-container {
  padding-bottom: 2rem;
}

/* Hero Section */
.profile-hero {
  position: relative;
  padding: 3rem 1rem 5rem;
  overflow: hidden;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  backdrop-filter: blur(10px);
}

.hero-content {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1.5rem;
  max-width: 900px;
  margin: 0 auto;
}

/* Avatar */
.avatar-wrapper {
  position: relative;
}

.avatar-image {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  object-fit: cover;
  border: 4px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  position: relative;
  z-index: 2;
}

.avatar-ring {
  position: absolute;
  top: -8px;
  left: -8px;
  right: -8px;
  bottom: -8px;
  border-radius: 50%;
  border: 2px solid rgba(11, 47, 229, 0.2);
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.20);
    opacity: 0.5;
  }
}

/* User Info */
.user-info {
  text-align: center;
  color: white;
}

.user-name {
  font-size: 2rem;
  font-weight: 700;
  margin: 0;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
  letter-spacing: -0.5px;
}

.user-email {
  font-size: 1rem;
  margin: 0.5rem 0 0;
  opacity: 0.9;
  font-weight: 400;
}

/* Content Wrapper */
.content-wrapper {
  max-width: 900px;
  margin: -2rem auto 0;
  padding: 0 1rem;
  position: relative;
  z-index: 10;
}

/* Modern Info Card */
.info-card-modern {
  background: white;
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.info-card-modern:hover {
  transform: translateY(-5px);
  box-shadow: 0 25px 70px rgba(0, 0, 0, 0.2);
}

/* Card Header */
.card-header {
  padding: 2rem 2rem 1rem;
  border-bottom: 1px solid #f0f0f0;
}

.card-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0 0 0.5rem;
  color: #1a1a1a;
  letter-spacing: -0.5px;
}

.decorative-line {
  width: 60px;
  height: 4px;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
  border-radius: 2px;
}

/* Info Grid */
.info-grid {
  padding: 1.5rem 2rem 2rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

/* Info Item */
.info-item {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 1.25rem;
  background: linear-gradient(135deg, #f8f9ff 0%, #f0f4ff 100%);
  border-radius: 12px;
  border: 1px solid rgba(102, 126, 234, 0.1);
  transition: all 0.3s ease;
}

.info-item:hover {
  background: linear-gradient(135deg, #f0f4ff 0%, #e8f0ff 100%);
  border-color: rgba(102, 126, 234, 0.3);
  transform: translateX(5px);
}

.info-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  background: white;
  border-radius: 10px;
  color: #667eea;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.15);
}

.info-content {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  flex: 1;
  min-width: 0;
}

.info-label {
  font-size: 0.75rem;
  font-weight: 600;
  color: #667eea;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-value {
  font-size: 1rem;
  font-weight: 500;
  color: #1a1a1a;
  word-break: break-word;
}

/* Responsive - Tablet */
@media (min-width: 640px) {
  .user-name {
    font-size: 2.5rem;
  }

  .user-email {
    font-size: 1.1rem;
  }

  .avatar-image {
    width: 140px;
    height: 140px;
  }
}

/* Responsive - Desktop */
@media (min-width: 768px) {
  .profile-hero {
    padding: 4rem 2rem 6rem;
  }

  .hero-content {
    flex-direction: row;
    justify-content: center;
    gap: 2.5rem;
  }

  .user-info {
    text-align: left;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .user-name {
    font-size: 3rem;
  }

  .user-email {
    font-size: 1.25rem;
  }

  .avatar-image {
    width: 160px;
    height: 160px;
  }

  .content-wrapper {
    padding: 0 2rem;
  }

  .info-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 1.5rem;
    padding: 2rem 2.5rem 2.5rem;
  }

  .card-header {
    padding: 2.5rem 2.5rem 1.5rem;
  }
}

/* Responsive - Large Desktop */
@media (min-width: 1024px) {
  .info-item:hover {
    transform: translateX(8px);
  }
}

/* Dark mode support (opcional) */
@media (prefers-color-scheme: dark) {
  .profile-container {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  }

  .info-card-modern {
    background: #1f2937;
  }

  .card-title {
    color: #f9fafb;
  }

  .info-label {
    color: #818cf8;
  }

  .info-value {
    color: #e5e7eb;
  }

  .info-item {
    background: linear-gradient(135deg, #2a2f3e 0%, #232833 100%);
    border-color: rgba(129, 140, 248, 0.2);
  }

  .info-item:hover {
    background: linear-gradient(135deg, #323847 0%, #2a2f3e 100%);
    border-color: rgba(129, 140, 248, 0.4);
  }

  .info-icon {
    background: #374151;
    color: #818cf8;
  }

  .card-header {
    border-bottom-color: #374151;
  }
}
</style>
