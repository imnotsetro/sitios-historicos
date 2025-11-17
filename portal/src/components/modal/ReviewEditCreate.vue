<template>
  <!-- Modal de Nueva/Editar Reseña -->
  <transition name="modal">
    <div v-if="isVisible" class="fixed inset-0 z-[99999] flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm"
         @click.self="closeModal">
      <div class="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto transform transition-all">
        <!-- Header del Modal -->
        <div class="bg-gradient-to-r from-amber-500 to-orange-500 dark:from-amber-600 dark:to-orange-600 p-6 flex items-center justify-between">
          <div class="flex items-center gap-3">
            <div class="p-2 bg-white/20 rounded-lg backdrop-blur-sm">
              <font-awesome-icon :icon="['fas', 'pen-to-square']" class="w-6 h-6 text-gray-900 dark:text-white" />
            </div>
            <h3 class="text-2xl font-bold text-gray-900 dark:text-white">
              {{ isEditMode ? 'Editar reseña' : 'Escribir una reseña' }}
            </h3>
          </div>
          <button
            @click="closeModal"
            :disabled="isSubmitting"
            class="p-2 hover:bg-white/20 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <font-awesome-icon :icon="['fas', 'times']" class="w-6 h-6 text-white" />
          </button>
        </div>

        <!-- Contenido del Modal -->
        <div class="p-6 space-y-6">
          <!-- Calificación -->
          <div>
            <label class="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-3 flex items-center gap-2">
              <font-awesome-icon :icon="['fas', 'star']" class="w-4 h-4 text-amber-500" />
              Calificación
            </label>
            <div class="flex items-center gap-2 bg-slate-50 dark:bg-slate-700/50 p-4 rounded-xl border-2 border-slate-200 dark:border-slate-600">
              <button
                v-for="star in 5"
                :key="star"
                @click="formData.rating = star"
                type="button"
                :disabled="isSubmitting"
                class="transition-all duration-200 hover:scale-125 active:scale-110 disabled:cursor-not-allowed disabled:hover:scale-100"
              >
                <font-awesome-icon
                  :icon="['fas', 'star']"
                  :class="star <= formData.rating ? 'text-amber-400' : 'text-slate-300 dark:text-slate-600'"
                  class="w-8 h-8"
                />
              </button>
              <span v-if="formData.rating" class="ml-3 text-slate-600 dark:text-slate-400 font-medium bg-white dark:bg-slate-800 px-3 py-1.5 rounded-lg">
                {{ formData.rating }} de 5
              </span>
            </div>
          </div>

          <!-- Comentario -->
          <div>
            <label class="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2 flex items-center gap-2">
              <font-awesome-icon :icon="['fas', 'comment-dots']" class="w-4 h-4 text-amber-500" />
              Tu comentario
            </label>
            <textarea
              v-model="formData.comment"
              rows="6"
              :disabled="isSubmitting"
              placeholder="Comparte tu experiencia visitando este sitio histórico..."
              class="w-full px-4 py-3 border-2 border-slate-300 dark:border-slate-600 rounded-xl
                     focus:border-amber-500 dark:focus:border-amber-400 focus:ring-2 focus:ring-amber-200 dark:focus:ring-amber-900/50
                     bg-white dark:bg-gray-700 text-slate-800 dark:text-slate-200
                     placeholder-slate-400 dark:placeholder-gray-400
                     transition-colors duration-200 resize-none
                     disabled:opacity-50 disabled:cursor-not-allowed"
            ></textarea>
            <div class="mt-2 flex items-center justify-between text-sm">
              <p class="text-slate-500 dark:text-slate-400">
                Mínimo 20 caracteres, máximo 1000
              </p>
              <span :class="[
                'font-bold px-2 py-1 rounded-lg',
                formData.comment.length < 20 ? 'text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20' :
                formData.comment.length > 1000 ? 'text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20' :
                'text-green-600 dark:text-green-400 bg-green-50 dark:bg-green-900/20'
              ]">
                {{ formData.comment.length }} / 1000
              </span>
            </div>
          </div>

          <!-- Mensaje de advertencia si no hay cambios -->
          <div
            v-if="isEditMode && !hasChanges"
            class="flex items-start gap-3 p-4 bg-amber-50 dark:bg-amber-900/20 border-2 border-amber-200 dark:border-amber-800 rounded-xl"
          >
            <font-awesome-icon :icon="['fas', 'info-circle']" class="w-5 h-5 text-amber-600 dark:text-amber-400 flex-shrink-0 mt-0.5" />
            <p class="text-sm text-amber-800 dark:text-amber-200">
              No has realizado ningún cambio en tu reseña
            </p>
          </div>

          <!-- Botones -->
          <div class="flex gap-3 pt-4 border-t border-slate-200 dark:border-slate-700">
            <button
              @click="closeModal"
              :disabled="isSubmitting"
              type="button"
              class="flex-1 px-6 py-3 border-2 border-slate-300 dark:border-slate-600 text-slate-700 dark:text-slate-300
                     hover:bg-slate-50 dark:hover:bg-slate-700 rounded-xl font-semibold
                     transition-all duration-300 hover:shadow-md
                     disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Cancelar
            </button>
            <button
              @click="handleSubmit"
              type="button"
              :disabled="!isFormValid || isSubmitting"
              class="flex-1 px-6 py-3 bg-gradient-to-bl from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600
                     text-gray-900 dark:text-white font-semibold rounded-xl transition-all duration-300 hover:shadow-lg
                     disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:shadow-none
                     hover:scale-105 active:scale-95 disabled:hover:scale-100
                     flex items-center justify-center gap-2"
            >
              <svg
                v-if="isSubmitting"
                class="animate-spin h-5 w-5"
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
              <font-awesome-icon v-else :icon="['fas', isEditMode ? 'save' : 'paper-plane']" class="w-5 h-5" />
              <span v-if="isSubmitting">{{ isEditMode ? 'Guardando...' : 'Enviando...' }}</span>
              <span v-else>{{ isEditMode ? 'Guardar cambios' : 'Enviar reseña' }}</span>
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
import { ref, computed, watch } from 'vue'

// Props
const props = defineProps({
  isVisible: {
    type: Boolean,
    default: false
  },
  isEditMode: {
    type: Boolean,
    default: false
  },
  initialRating: {
    type: Number,
    default: 0
  },
  initialComment: {
    type: String,
    default: ''
  }
})

// Emits
const emit = defineEmits(['close', 'submit'])

// Estados
const formData = ref({
  rating: props.initialRating,
  comment: props.initialComment
})

const isSubmitting = ref(false)
const showToast = ref(false)
const toastMessage = ref('')
const toastSubMessage = ref('')
const toastType = ref('success')

// Computed para verificar si hay cambios
const hasChanges = computed(() => {
  if (!props.isEditMode) return true

  return formData.value.rating !== props.initialRating ||
         formData.value.comment.trim() !== props.initialComment.trim()
})

// Computed para validar el formulario
const isFormValid = computed(() => {
  const basicValidation = formData.value.rating > 0 &&
         formData.value.comment.length >= 20 &&
         formData.value.comment.length <= 1000

  // Si estamos en modo edición, también verificar que haya cambios
  if (props.isEditMode) {
    return basicValidation && hasChanges.value
  }

  return basicValidation
})

// Watch para actualizar el formulario cuando cambien las props
watch(() => props.isVisible, (newValue) => {
  if (newValue) {
    formData.value = {
      rating: props.initialRating,
      comment: props.initialComment
    }
  }
})

watch(() => [props.initialRating, props.initialComment], ([newRating, newComment]) => {
  if (props.isVisible) {
    formData.value = {
      rating: newRating,
      comment: newComment
    }
  }
})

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

// Función para cerrar el modal
const closeModal = () => {
  if (!isSubmitting.value) {
    formData.value = {
      rating: 0,
      comment: ''
    }
    emit('close')
  }
}

// Función para manejar el envío
const handleSubmit = async () => {
  if (!isFormValid.value || isSubmitting.value) return

  // Verificación adicional en modo edición
  if (props.isEditMode && !hasChanges.value) {
    displayToast(
      'Sin cambios',
      'No has realizado ninguna modificación',
      'error'
    )
    return
  }

  isSubmitting.value = true

  try {
    // Emitir evento de submit con los datos del formulario
    await emit('submit', {
      rating: formData.value.rating,
      comment: formData.value.comment
    })

    // Mostrar toast de éxito
    if (props.isEditMode) {
      displayToast(
        '¡Reseña actualizada!',
        'Tus cambios han sido guardados correctamente',
        'success'
      )
    } else {
      displayToast(
        '¡Reseña enviada!',
        'Tu reseña está pendiente de aprobación',
        'success'
      )
    }

    // Cerrar el modal después de un breve delay
    setTimeout(() => {
      closeModal()
    }, 300)
  } catch (err) {
    // Mostrar toast de error
    displayToast(
      props.isEditMode ? 'Error al actualizar' : 'Error al enviar',
      err.message || 'Por favor, intenta de nuevo',
      'error'
    )
  } finally {
    isSubmitting.value = false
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
