<template>
  <div class="bg-slate-50 dark:bg-slate-800">
    <div class="w-full container mx-auto">
      <div class="relative min-h-[700px] flex overflow-hidden">
        <!-- Video de fondo con máscara radial -->
        <div class="absolute inset-0 z-0 w-full md:w-3/4">
          <video
            autoplay
            loop
            muted
            playsinline
            class="w-full h-full bg-slate-50 dark:bg-slate-800 object-cover"
          >
            <source :src="backgroundVideo" type="video/webm" />
          </video>
          <!-- Overlay oscuro -->
          <div class="absolute inset-0 bg-black/30 dark:bg-black/50"></div>
          <!-- Máscara radial desde la derecha -->
          <div class="absolute inset-0 bg-gradient-to-t from-20% lg:bg-gradient-to-l from-slate-50 dark:from-slate-800 via-transparent to-transparent"></div>
          <div class="absolute inset-0 bg-radial-[at_50%_100%] lg:bg-radial-[at_100%_50%] from-20% via-80% to-90% from-slate-50 dark:from-slate-800 via-transparent to-transparent"></div>
        </div>

        <!-- Contenido -->
        <div class="relative z-10 w-full px-4 sm:px-6 lg:px-8 self-end lg:self-center pb-12 lg:pb-0">
          <div class="max-w-xl mx-auto lg:ml-auto lg:mr-0">
            <div class="space-y-6">
              <!-- Título -->
              <div class="text-center lg:text-right">
                <h1 class="text-3xl sm:text-4xl md:text-5xl font-bold text-gray-900 dark:text-white mb-3">
                  Descubre Sitios Históricos
                </h1>
                <p class="text-base sm:text-lg text-gray-700 dark:text-gray-200">
                  Explora la historia y cultura de los lugares más emblemáticos
                </p>
              </div>

              <!-- Buscador -->
              <div class="space-y-5">
                <div class="flex flex-col sm:flex-row gap-2 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 p-2 rounded-lg shadow-xl">
                  <div class="relative flex-1">
                    <font-awesome-icon
                      :icon="['fas', 'search']"
                      class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 text-sm"
                    />
                    <input
                      type="text"
                      v-model="searchQuery"
                      placeholder="Buscar sitios, monumentos..."
                      class="w-full pl-10 pr-3 py-3 text-sm text-gray-900 dark:text-white bg-transparent border-none focus:outline-none focus:ring-0"
                      @keyup.enter="handleSearch"
                    />
                  </div>
                  <button
                    @click="handleSearch"
                    class="px-6 py-3 bg-blue-600 hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600 text-white text-sm font-semibold rounded-md transition-colors flex items-center justify-center space-x-2 whitespace-nowrap"
                  >
                    <span>Buscar</span>
                    <font-awesome-icon :icon="['fas', 'arrow-right']" class="text-xs" />
                  </button>
                </div>

                <!-- Separador con "o" -->
                <div class="relative flex items-center">
                  <div class="flex-1 border-t border-gray-300 dark:border-gray-600"></div>
                  <span class="px-3 text-xs text-gray-500 dark:text-gray-400 font-medium">o</span>
                  <div class="flex-1 border-t border-gray-300 dark:border-gray-600"></div>
                </div>

                <!-- Link búsqueda avanzada -->
                <div class="text-center lg:text-right">
                  <router-link
                    to="/busqueda-avanzada"
                    class="inline-flex items-center space-x-2 text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-colors text-sm font-medium group"
                  >
                    <span>Prueba el buscador avanzado</span>
                    <font-awesome-icon
                      :icon="['fas', 'arrow-right']"
                      class="text-xs group-hover:translate-x-1 transition-transform"
                    />
                  </router-link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const searchQuery = ref('')
const backgroundVideo = ref('/video/videoplayback.webm')

const handleSearch = () => {
  if (searchQuery.value.trim()) {
    router.push({ path: '/buscar', query: { q: searchQuery.value } })
  }
}
</script>