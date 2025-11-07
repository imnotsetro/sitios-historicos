<script setup>
const props = defineProps({
  id: Number,
  name: String,
  image: String,
  city: String,
  province: String,
  status: String,
  tags: Array
})

const getStatusColor = (status) => {
  const colors = {
    'Bueno': 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-300',
    'Malo': 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-300',
    'Regular': 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-300'
  }
  return colors[status] || 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300'
}
</script>

<template>
  <div class="max-w-sm bg-white border border-gray-200 rounded-lg shadow dark:bg-gray-800 dark:border-gray-700 hover:shadow-xl transition-shadow duration-300">
    <!-- Imagen del sitio -->
    <div class="relative overflow-hidden rounded-t-lg">
      <img
        class="w-full h-48 object-cover hover:scale-105 transition-transform duration-300"
        :src="image"
        :alt="name"
      />
      <!-- Badge de estado -->
      <div class="absolute top-3 right-3">
        <span
          class="text-xs font-semibold px-2.5 py-1 rounded-full"
          :class="getStatusColor(status)"
        >
          {{ status }}
        </span>
      </div>
    </div>

    <!-- Contenido de la card -->
    <div class="p-5">
      <!-- Nombre del sitio -->
      <h5 class="mb-2 text-xl font-bold tracking-tight text-gray-900 dark:text-white line-clamp-2">
        {{ name }}
      </h5>

      <!-- Ubicación -->
      <div class="flex items-center mb-3 text-sm text-gray-600 dark:text-gray-400">
        <svg class="w-4 h-4 mr-1.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20" xmlns="http://www.w3.org/2000/svg">
          <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"></path>
        </svg>
        <span class="truncate">{{ city }}, {{ province }}</span>
      </div>

      <!-- Tags -->
      <div class="flex flex-wrap gap-2 mb-4">
        <span
          v-for="(tag, index) in tags?.slice(0, 5)"
          :key="index"
          class="inline-flex items-center px-2.5 py-0.5 text-xs font-medium rounded bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300"
        >
          {{ tag }}
        </span>
      </div>

      <!-- Botón de acción -->
      <button
        class="w-full inline-flex items-center justify-center px-4 py-2 text-sm font-medium text-white bg-blue-700 rounded-lg hover:bg-blue-800 focus:ring-4 focus:outline-none focus:ring-blue-300 dark:bg-blue-600 dark:hover:bg-blue-700 dark:focus:ring-blue-800 transition-colors duration-200"
      >
        Ver detalles
        <svg class="w-4 h-4 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path>
        </svg>
      </button>
    </div>
  </div>
</template>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
