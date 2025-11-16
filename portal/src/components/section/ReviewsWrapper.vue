<template>
  <div>
    <!-- ReviewsSection (Vista Compacta) -->
    <ReviewsSection
      v-if="!showFullView"
      :site-id="siteId"
      @toggle-full-view="showFullView = true"
    />

    <!-- ReviewsSectionFull (Vista Completa) -->
    <div v-else>
      <!-- Botón para volver a la vista compacta -->
      <div class="container mx-auto px-4 py-6">
        <div class="max-w-4xl mx-auto">
          <button
            @click="showFullView = false"
            class="group inline-flex items-center gap-3 px-6 py-3
                   bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700
                   border-2 border-amber-500 dark:border-amber-600
                   text-amber-600 dark:text-amber-400 font-semibold
                   rounded-xl transition-all duration-300 hover:shadow-lg
                   hover:scale-105 active:scale-95 shadow-md"
          >
            <font-awesome-icon :icon="['fas', 'arrow-left']"
                              class="w-5 h-5 transition-transform group-hover:-translate-x-1" />
            <span>Volver</span>
          </button>
        </div>
      </div>

      <!-- Componente de vista completa -->
      <ReviewsSectionFull
        :site-id="siteId"
      />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import ReviewsSection from './ReviewsSection.vue'
import ReviewsSectionFull from './ReviewsSectionFull.vue'

// Props
const props = defineProps({
  siteId: {
    type: [String, Number],
    required: true
  }
})

// Estado para controlar qué vista mostrar
const showFullView = ref(false)
</script>

<style scoped>
/* Estilos adicionales si son necesarios */
</style>
