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

const getStatusConfig = (status) => {
  const configs = {
    'Bueno': {
      color: 'bg-emerald-500 dark:bg-emerald-600',
      icon: 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z'
    },
    'Regular': {
      color: 'bg-amber-500 dark:bg-amber-600',
      icon: 'M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z'
    },
    'Malo': {
      color: 'bg-red-500 dark:bg-red-600',
      icon: 'M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z'
    }
  }
  return configs[status] || {
    color: 'bg-gray-500 dark:bg-gray-600',
    icon: 'M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z'
  }
}

const statusConfig = getStatusConfig(props.status)
</script>

<template>
  <article class="group relative bg-white dark:bg-gray-800 rounded-xl shadow-md hover:shadow-2xl transition-all duration-300 overflow-hidden border border-gray-100 dark:border-gray-700 hover:border-blue-300 dark:hover:border-blue-600 cursor-pointer">
    <!-- Overlay de hover -->
    <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-black/0 to-black/0 opacity-0 group-hover:opacity-100 transition-opacity duration-300 z-10 pointer-events-none"></div>

    <!-- Imagen del sitio -->
    <div class="relative overflow-hidden h-56">
      <img
        class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
        :src="image"
        :alt="name"
        loading="lazy"
      />

      <!-- Badge de estado -->
      <div class="absolute top-4 right-4 z-20">
        <div :class="[statusConfig.color, 'flex items-center gap-1.5 px-3 py-1.5 rounded-full shadow-lg backdrop-blur-sm bg-opacity-95']">
          <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" :d="statusConfig.icon"></path>
          </svg>
          <span class="text-xs font-semibold text-white">{{ status }}</span>
        </div>
      </div>

      <!-- Gradiente inferior -->
      <div class="absolute bottom-0 left-0 right-0 h-24 bg-gradient-to-t from-gray-900/80 to-transparent"></div>
    </div>

    <!-- Contenido de la card -->
    <div class="p-5 relative">
      <!-- Nombre del sitio -->
      <h3 class="mb-3 text-xl font-bold text-gray-900 dark:text-white line-clamp-2 group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors duration-200">
        {{ name }}
      </h3>

      <!-- Ubicación -->
      <div class="flex items-start gap-2 mb-4 text-sm text-gray-600 dark:text-gray-400">
        <svg class="w-5 h-5 text-blue-500 dark:text-blue-400 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"></path>
        </svg>
        <div class="flex-1 min-w-0">
          <p class="font-medium text-gray-900 dark:text-white truncate">{{ city }}</p>
          <p class="text-xs truncate">{{ province }}</p>
        </div>
      </div>

      <!-- Tags -->
      <div v-if="tags && tags.length > 0" class="flex flex-wrap gap-1.5 mb-4 min-h-[28px]">
        <span
          v-for="(tag, index) in tags?.slice(0, 3)"
          :key="index"
          class="inline-flex items-center px-2.5 py-1 text-xs font-medium rounded-md bg-blue-50 text-blue-700 dark:bg-blue-900 dark:text-blue-300 border border-blue-200 dark:border-blue-800"
        >
          <svg class="w-3 h-3 mr-1" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M17.707 9.293a1 1 0 010 1.414l-7 7a1 1 0 01-1.414 0l-7-7A.997.997 0 012 10V5a3 3 0 013-3h5c.256 0 .512.098.707.293l7 7zM5 6a1 1 0 100-2 1 1 0 000 2z" clip-rule="evenodd"></path>
          </svg>
          {{ tag }}
        </span>
        <span
          v-if="tags && tags.length > 3"
          class="inline-flex items-center px-2.5 py-1 text-xs font-medium rounded-md bg-gray-100 text-gray-600 dark:bg-gray-700 dark:text-gray-400"
        >
          +{{ tags.length - 3 }}
        </span>
      </div>
    </div>

    <!-- Indicador de hover -->
    <div class="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-blue-600 via-purple-600 to-blue-600 transform scale-x-0 group-hover:scale-x-100 transition-transform duration-300 origin-left"></div>
  </article>
</template>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
