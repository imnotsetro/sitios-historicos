<template>
  <div v-if="isLoggedIn" class="favorite-button-wrapper">
    <button
      @click="toggleFavorite"
      :disabled="isLoading"
      :class="[
        'favorite-btn group relative',
        'w-14 h-14 sm:w-16 sm:h-16 md:w-20 md:h-20',
        'rounded-full',
        'transition-all duration-500 ease-out',
        'focus:outline-none focus:ring-4 focus:ring-offset-2 focus:ring-offset-white dark:focus:ring-offset-slate-900',
        'disabled:opacity-50 disabled:cursor-not-allowed',
        'hover:scale-110 active:scale-95',
        'shadow-xl hover:shadow-2xl',
        isFavorite
          ? 'bg-gradient-to-br from-pink-500 via-rose-500 to-red-500 focus:ring-pink-500/50 border-2 border-pink-600 dark:border-pink-400'
          : 'bg-white dark:bg-slate-800 border-2 border-slate-400 dark:border-slate-600 focus:ring-slate-400/50 hover:border-pink-400 dark:hover:border-pink-500'
      ]"
      :title="isFavorite ? 'Quitar de favoritos' : 'Añadir a favoritos'"
    >
      <!-- Efecto de onda al hacer click -->
      <span
        v-if="showRipple"
        class="absolute inset-0 rounded-full bg-pink-400 animate-ripple"
      ></span>

      <!-- Brillo rotativo para botón activo -->
      <span
        v-if="isFavorite"
        class="absolute inset-0 rounded-full bg-gradient-to-r from-transparent via-white/40 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500 animate-shine"
      ></span>

      <!-- Contenedor del icono -->
      <span class="relative flex items-center justify-center w-full h-full">
        <!-- Loading spinner -->
        <svg
          v-if="isLoading"
          class="animate-spin h-7 w-7 sm:h-8 sm:w-8 md:h-10 md:w-10"
          :class="isFavorite ? 'text-white' : 'text-slate-700 dark:text-slate-300'"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle
            class="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            stroke-width="3"
          ></circle>
          <path
            class="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          ></path>
        </svg>

        <!-- Icono de corazón -->
        <font-awesome-icon
          v-else
          :icon="['fas', 'heart']"
          :class="[
            'w-7 h-7 sm:w-8 sm:h-8 md:w-10 md:h-10',
            'transition-all duration-300',
            isFavorite
              ? 'text-pink-500 scale-100 animate-heartbeat-smooth filter drop-shadow-[0_0_12px_rgba(255,255,255,0.8)]'
              : 'text-slate-400 dark:text-slate-500 scale-90 group-hover:scale-100 group-hover:text-pink-500 dark:group-hover:text-pink-400 group-hover:drop-shadow-[0_0_8px_rgba(236,72,153,0.6)]'
          ]"
        />
      </span>

      <!-- Partículas explosivas -->
      <transition name="particles">
        <div v-if="showParticles" class="absolute inset-0 pointer-events-none overflow-visible">
          <span
            v-for="i in 12"
            :key="i"
            :class="['absolute w-2 h-2 rounded-full bg-pink-400', `particle-${i}`]"
            :style="{ left: '50%', top: '50%' }"
          ></span>
        </div>
      </transition>
    </button>

    <!-- Toast notification -->
    <Teleport to="body">
      <transition name="toast">
        <div
          v-if="showToast"
          :class="[
            'fixed bottom-6 right-6 z-50',
            'px-6 py-4 rounded-2xl',
            'shadow-2xl backdrop-blur-md',
            'flex items-center gap-3',
            'max-w-sm',
            toastType === 'success'
              ? 'bg-white/90 dark:bg-slate-800/90 border-2 border-pink-200 dark:border-pink-800'
              : 'bg-red-50/90 dark:bg-red-900/90 border-2 border-red-300 dark:border-red-700'
          ]"
        >
          <font-awesome-icon
            :icon="['fas', toastType === 'success' ? 'heart' : 'exclamation-circle']"
            :class="[
              'w-6 h-6',
              toastType === 'success'
                ? 'text-pink-500'
                : 'text-red-500'
            ]"
          />
          <div class="flex-1">
            <p class="font-bold text-slate-900 dark:text-white">{{ toastMessage }}</p>
            <p v-if="toastSubMessage" class="text-sm text-slate-600 dark:text-slate-300">
              {{ toastSubMessage }}
            </p>
          </div>
        </div>
      </transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useAuthStore } from '@/stores'
import { apiService } from '@/api.js'

// Props
const props = defineProps({
  siteId: {
    type: [String, Number],
    required: true
  },
  initialIsFavorite: {
    type: Boolean,
    default: false
  },
  initialFavoritesCount: {
    type: Number,
    default: 0
  }
})

// Auth Store
const authStore = useAuthStore()
const { isLoggedIn } = storeToRefs(authStore)

// Estados
const isFavorite = ref(props.initialIsFavorite)
const favoritesCount = ref(props.initialFavoritesCount)
const isLoading = ref(false)
const showParticles = ref(false)
const showRipple = ref(false)
const showToast = ref(false)
const toastMessage = ref('')
const toastSubMessage = ref('')
const toastType = ref('success')

// Función para mostrar toast
const displayToast = (message, subMessage = '', type = 'success') => {
  toastMessage.value = message
  toastSubMessage.value = subMessage
  toastType.value = type
  showToast.value = true

  setTimeout(() => {
    showToast.value = false
  }, 3500)
}

// Función para mostrar partículas
const triggerParticles = () => {
  showParticles.value = true
  setTimeout(() => {
    showParticles.value = false
  }, 1200)
}

// Función para efecto ripple
const triggerRipple = () => {
  showRipple.value = true
  setTimeout(() => {
    showRipple.value = false
  }, 600)
}

// Función para alternar favorito
const toggleFavorite = async () => {
  if (isLoading.value || !isLoggedIn.value) return

  isLoading.value = true
  triggerRipple()

  try {
    if (isFavorite.value) {
      // Eliminar de favoritos
      const res = await apiService.delete(`api/favorites/${props.siteId}`)
      const data = res.data

      if (data.error) {
        throw new Error(data.error)
      }

      isFavorite.value = false
      favoritesCount.value = Math.max(0, favoritesCount.value - 1)
      displayToast('Eliminado de favoritos', 'Fue removido de tu colección', 'success')
    } else {
      // Agregar a favoritos
      const res = await apiService.post(`api/favorites/${props.siteId}`)
      const data = res.data

      if (data.error) {
        throw new Error(data.error)
      }

      isFavorite.value = true
      favoritesCount.value += 1
      triggerParticles()
      displayToast('¡Agregado a favoritos!', 'Guardado en tu colección', 'success')
    }
  } catch (err) {
    console.error('Error al alternar favorito:', err)
    displayToast(
      'Error al actualizar',
      err.message || 'Por favor, intenta de nuevo',
      'error'
    )
  } finally {
    isLoading.value = false
  }
}

// Watch para cambios en el login
watch(isLoggedIn, (newValue) => {
  if (!newValue) {
    isFavorite.value = false
  }
})

// Watch para cambios en las props iniciales
watch(() => props.initialIsFavorite, (newValue) => {
  isFavorite.value = newValue
})

watch(() => props.initialFavoritesCount, (newValue) => {
  favoritesCount.value = newValue
})
</script>

<style scoped>
/* Animación suave del corazón */
@keyframes heartbeat-smooth {
  0%, 100% {
    transform: scale(1);
  }
  15% {
    transform: scale(1.2);
  }
  30% {
    transform: scale(1.1);
  }
  45% {
    transform: scale(1.25);
  }
  60% {
    transform: scale(1.15);
  }
}

.animate-heartbeat-smooth {
  animation: heartbeat-smooth 1.2s ease-in-out;
}

/* Efecto de brillo rotativo */
@keyframes shine {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.animate-shine {
  animation: shine 3s linear infinite;
}

/* Efecto de onda (ripple) */
@keyframes ripple {
  0% {
    transform: scale(0);
    opacity: 1;
  }
  100% {
    transform: scale(2.5);
    opacity: 0;
  }
}

.animate-ripple {
  animation: ripple 0.6s ease-out;
}

/* Animaciones de partículas en todas direcciones */
@keyframes particle-burst {
  0% {
    transform: translate(0, 0) scale(1);
    opacity: 1;
  }
  100% {
    opacity: 0;
    transform: var(--particle-end) scale(0);
  }
}

.particle-1 { --particle-end: translate(-50px, -50px); animation: particle-burst 1s ease-out; }
.particle-2 { --particle-end: translate(0, -60px); animation: particle-burst 1s ease-out 0.05s; }
.particle-3 { --particle-end: translate(50px, -50px); animation: particle-burst 1s ease-out 0.1s; }
.particle-4 { --particle-end: translate(60px, 0); animation: particle-burst 1s ease-out 0.15s; }
.particle-5 { --particle-end: translate(50px, 50px); animation: particle-burst 1s ease-out 0.2s; }
.particle-6 { --particle-end: translate(0, 60px); animation: particle-burst 1s ease-out 0.25s; }
.particle-7 { --particle-end: translate(-50px, 50px); animation: particle-burst 1s ease-out 0.3s; }
.particle-8 { --particle-end: translate(-60px, 0); animation: particle-burst 1s ease-out 0.35s; }
.particle-9 { --particle-end: translate(-40px, -30px); animation: particle-burst 1s ease-out 0.08s; }
.particle-10 { --particle-end: translate(40px, -30px); animation: particle-burst 1s ease-out 0.13s; }
.particle-11 { --particle-end: translate(40px, 30px); animation: particle-burst 1s ease-out 0.18s; }
.particle-12 { --particle-end: translate(-40px, 30px); animation: particle-burst 1s ease-out 0.23s; }

/* Transiciones de partículas */
.particles-enter-active {
  transition: opacity 0.2s ease-out;
}

.particles-leave-active {
  transition: opacity 0.8s ease-in;
}

.particles-enter-from,
.particles-leave-to {
  opacity: 0;
}

/* Transiciones del toast */
.toast-enter-active {
  transition: all 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.toast-leave-active {
  transition: all 0.3s ease-in;
}

.toast-enter-from {
  transform: translateY(30px) scale(0.8);
  opacity: 0;
}

.toast-leave-to {
  transform: translateY(20px) scale(0.9);
  opacity: 0;
}

/* Ajustes responsive */
@media (max-width: 640px) {
  .toast-enter-from {
    transform: translateX(100%) scale(0.8);
  }
}
</style>