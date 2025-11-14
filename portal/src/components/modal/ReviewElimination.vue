<template>
  <!-- Modal de Confirmación de Eliminación -->
  <transition name="modal">
    <div v-if="isVisible" class="fixed inset-0 z-[99999] flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm"
         @click.self="closeModal">
      <div class="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl max-w-md w-full transform transition-all">
        <!-- Header del Modal -->
        <div class="bg-gradient-to-r from-red-500 to-red-600 dark:from-red-600 dark:to-red-700 p-6">
          <div class="flex items-center gap-3">
            <div class="p-2 bg-white/20 rounded-lg backdrop-blur-sm">
              <font-awesome-icon :icon="['fas', 'trash']" class="w-6 h-6 text-white" />
            </div>
            <h3 class="text-2xl font-bold text-white">Eliminar reseña</h3>
          </div>
        </div>

        <!-- Contenido del Modal -->
        <div class="p-6">
          <div class="flex items-start gap-4 mb-6">
            <div class="flex-shrink-0 w-12 h-12 rounded-full bg-red-100 dark:bg-red-900/30 flex items-center justify-center">
              <font-awesome-icon :icon="['fas', 'exclamation-triangle']" class="w-6 h-6 text-red-600 dark:text-red-400" />
            </div>
            <div>
              <p class="text-slate-700 dark:text-slate-300 font-medium mb-2">
                ¿Estás seguro de que deseas eliminar tu reseña?
              </p>
              <p class="text-sm text-slate-500 dark:text-slate-400">
                Esta acción no se puede deshacer y tu reseña será eliminada permanentemente.
              </p>
            </div>
          </div>

          <!-- Botones -->
          <div class="flex gap-3">
            <button
              @click="closeModal"
              :disabled="isDeleting"
              type="button"
              class="flex-1 px-6 py-3 border-2 border-slate-300 dark:border-slate-600 text-slate-700 dark:text-slate-300
                     hover:bg-slate-50 dark:hover:bg-slate-700 rounded-xl font-semibold
                     transition-all duration-300 hover:shadow-md
                     disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Cancelar
            </button>
            <button
              @click="confirmDelete"
              :disabled="isDeleting"
              type="button"
              class="flex-1 px-6 py-3 bg-gradient-to-bl from-red-500 to-red-600 hover:from-red-600 hover:to-red-700
                     text-gray-900 dark:text-white font-semibold rounded-xl transition-all duration-300 hover:shadow-lg
                     hover:scale-105 active:scale-95 disabled:hover:scale-100
                     disabled:opacity-50 disabled:cursor-not-allowed
                     flex items-center justify-center gap-2"
            >
              <svg
                v-if="isDeleting"
                class="animate-spin h-5 w-5 text-white"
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
              <span v-if="isDeleting">Eliminando...</span>
              <span v-else>Eliminar</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </transition>

  <!-- Toast notification -->
  <transition name="toast">
    <div
      v-if="showToast"
      :class="[
        'fixed bottom-6 right-6 z-[100000]',
        'px-6 py-4 rounded-2xl',
        'shadow-2xl backdrop-blur-md',
        'flex items-center gap-3',
        'max-w-sm',
        toastType === 'success'
          ? 'bg-white/90 dark:bg-slate-800/90 border-2 border-green-200 dark:border-green-800'
          : 'bg-red-50/90 dark:bg-red-900/90 border-2 border-red-300 dark:border-red-700'
      ]"
    >
      <div
        :class="[
          'flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center',
          toastType === 'success'
            ? 'bg-green-100 dark:bg-green-900/50'
            : 'bg-red-100 dark:bg-red-900/50'
        ]"
      >
        <font-awesome-icon
          :icon="['fas', toastType === 'success' ? 'check-circle' : 'exclamation-circle']"
          :class="[
            'w-6 h-6',
            toastType === 'success'
              ? 'text-green-600 dark:text-green-400'
              : 'text-red-600 dark:text-red-400'
          ]"
        />
      </div>
      <div class="flex-1">
        <p class="font-bold text-slate-900 dark:text-white">{{ toastMessage }}</p>
        <p v-if="toastSubMessage" class="text-sm text-slate-600 dark:text-slate-300">
          {{ toastSubMessage }}
        </p>
      </div>
      <button
        @click="showToast = false"
        class="flex-shrink-0 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 transition-colors"
      >
        <font-awesome-icon :icon="['fas', 'times']" class="w-4 h-4" />
      </button>
    </div>
  </transition>
</template>

<script setup>
import { ref } from 'vue'

// Props
const props = defineProps({
  isVisible: {
    type: Boolean,
    default: false
  },
  reviewId: {
    type: [String, Number],
    default: null
  }
})

// Emits
const emit = defineEmits(['close', 'confirm'])

// Estados
const isDeleting = ref(false)
const showToast = ref(false)
const toastMessage = ref('')
const toastSubMessage = ref('')
const toastType = ref('success')

// Función para cerrar el modal
const closeModal = () => {
  if (!isDeleting.value) {
    emit('close')
  }
}

// Función para mostrar toast
const displayToast = (message, subMessage = '', type = 'success') => {
  toastMessage.value = message
  toastSubMessage.value = subMessage
  toastType.value = type
  showToast.value = true

  setTimeout(() => {
    showToast.value = false
  }, 4000)
}

// Función para confirmar eliminación
const confirmDelete = async () => {
  if (isDeleting.value) return

  isDeleting.value = true

  try {
    // Emitir evento de confirmación y esperar resultado
    await emit('confirm', props.reviewId)

    // Mostrar toast de éxito
    displayToast(
      '¡Reseña eliminada!',
      'Tu reseña ha sido eliminada correctamente',
      'success'
    )

    // Cerrar el modal después de un breve delay
    setTimeout(() => {
      emit('close')
    }, 300)
  } catch (err) {
    // Mostrar toast de error
    displayToast(
      'Error al eliminar',
      err.message || 'Por favor, intenta de nuevo',
      'error'
    )
  } finally {
    isDeleting.value = false
  }
}
</script>

<style scoped>
/* Transición del modal */
.modal-enter-active,
.modal-leave-active {
  transition: all 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-from .bg-white,
.modal-leave-to .bg-white,
.modal-enter-from .dark\:bg-gray-800,
.modal-leave-to .dark\:bg-gray-800 {
  transform: scale(0.9);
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

  .fixed.bottom-6.right-6 {
    bottom: 1rem;
    right: 1rem;
    left: 1rem;
    max-width: calc(100% - 2rem);
  }
}
</style>
