<template>
  <div class="container mx-auto px-4 py-10">
    <!-- Loading state -->
    <div v-if="loading" class="max-w-4xl mx-auto">
      <div class="bg-white rounded-2xl shadow-xl overflow-hidden border border-slate-200 animate-pulse">
        <div class="bg-slate-200 h-64"></div>
        <div class="p-8 space-y-4">
          <div class="h-6 bg-slate-200 rounded w-3/4"></div>
          <div class="h-4 bg-slate-200 rounded w-1/2"></div>
        </div>
      </div>
    </div>

    <!-- Error state -->
    <div v-else-if="error" class="max-w-4xl mx-auto">
      <div class="bg-red-50 border border-red-200 rounded-2xl p-8 text-center">
        <font-awesome-icon :icon="['fas', 'exclamation-circle']" class="w-16 h-16 text-red-500 mb-4" />
        <h2 class="text-2xl font-bold text-red-800 mb-2">Error al cargar el sitio</h2>
        <p class="text-red-600">{{ error }}</p>
      </div>
    </div>

    <!-- Content -->
    <div v-else-if="site" class="max-w-4xl mx-auto">
      <!-- Card principal -->
      <div class="bg-white rounded-2xl shadow-xl overflow-hidden border border-slate-200">
        <!-- Encabezado -->
        <div class="bg-gradient-to-r from-indigo-600 to-purple-600 p-6 md:p-8">
          <h1 class="text-3xl md:text-4xl lg:text-5xl font-bold text-gray-800 dark:text-white mb-4">
            {{ site.name }}
          </h1>

          <!-- Ubicación -->
          <div class="flex items-center text-gray-700 dark:text-white/90 mb-4">
            <font-awesome-icon :icon="['fas', 'location-dot']" class="w-5 h-5 mr-2 flex-shrink-0" />
            <span class="text-lg md:text-xl">
              {{ site.city }}, {{ site.province }}
            </span>
          </div>

          <!-- Estado de conservación -->
          <div class="inline-flex items-center">
            <span
              :class="getStatusColor(site.conservation_status)"
              class="px-4 py-2 rounded-full text-sm font-semibold border-2 backdrop-blur-sm"
            >
              Estado: {{ site.conservation_status }}
            </span>
          </div>
        </div>

        <!-- Contenido -->
        <div class="p-6 md:p-8">
          <!-- Descripción colapsable -->
          <div class="mb-8">
            <button
              @click="isDescriptionExpanded = !isDescriptionExpanded"
              class="w-full flex items-center justify-between p-4 bg-slate-50 hover:bg-slate-100
                     rounded-xl transition-all duration-300 border border-slate-200
                     hover:shadow-md hover:border-indigo-200"
            >
              <h2 class="text-xl md:text-2xl font-semibold text-slate-800 flex items-center gap-2">
                <font-awesome-icon :icon="['fas', 'align-left']" class="w-5 h-5 text-indigo-500" />
                Descripción
              </h2>
              <font-awesome-icon
                :icon="['fas', isDescriptionExpanded ? 'chevron-up' : 'chevron-down']"
                class="w-6 h-6 text-slate-600 flex-shrink-0 transition-transform duration-300"
              />
            </button>

            <transition name="fade-slide">
              <div
                v-if="isDescriptionExpanded"
                class="mt-4 p-5 bg-white border-l-4 border-indigo-500 rounded-r-xl shadow-sm"
              >
                <p class="text-slate-700 leading-relaxed text-base md:text-lg">
                  {{ site.full_description }}
                </p>
              </div>
            </transition>
          </div>

          <!-- Tags -->
          <div v-if="site.tags" class="mt-8">
            <div class="flex items-center mb-5">
              <font-awesome-icon :icon="['fas', 'tags']" class="w-5 h-5 text-indigo-600 mr-2" />
              <h2 class="text-xl md:text-2xl font-semibold text-slate-800">
                Etiquetas
              </h2>
            </div>

            <div class="flex flex-wrap gap-2 md:gap-3">
              <a
                v-for="(tag, index) in site.tags"
                :key="index"
                href="#"
                @click.prevent="handleTagClick(tag)"
                class="px-4 py-2 bg-indigo-50 hover:bg-indigo-100 text-indigo-700
                       rounded-full text-sm md:text-base font-medium
                       transition-all duration-300 hover:shadow-lg hover:shadow-indigo-200/50
                       border border-indigo-100 hover:border-indigo-300
                       hover:scale-105 active:scale-95"
              >
                {{ tag }}
              </a>
            </div>
          </div>
        </div>
      </div>

      <!-- Footer informativo -->
      <div class="mt-8 text-center">
        <p class="text-sm text-slate-600 bg-white/60 backdrop-blur-sm inline-block px-6 py-3 rounded-full border border-slate-200">
          <font-awesome-icon :icon="['fas', 'hand-pointer']" class="w-4 h-4 mr-2 text-indigo-500" />
          Haz clic en las etiquetas para explorar sitios relacionados
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const site = ref(null)
const loading = ref(true)
const error = ref(null)
const isDescriptionExpanded = ref(false)

const getStatusColor = (status) => {
  const colors = {
    "Excelente": "bg-green-100 text-green-800 border-green-300",
    "Bueno": "bg-blue-100 text-blue-800 border-blue-300",
    "Regular": "bg-yellow-100 text-yellow-800 border-yellow-300",
    "Malo": "bg-orange-100 text-orange-800 border-orange-300",
    "Crítico": "bg-red-100 text-red-800 border-red-300"
  }
  return colors[status] || "bg-slate-100 text-slate-800 border-slate-300"
}

const handleTagClick = (tag) => {
  console.log('Tag clicked:', tag)
  // Aquí puedes implementar la lógica de navegación o filtrado
  // Por ejemplo: router.push({ name: 'search', query: { tag: tag } })
}

onMounted(async () => {
  try {
    loading.value = true
    const params = new URLSearchParams();
    params.append("site_id", route.params.siteId);
    const res = await fetch(`http://localhost:5000/api/site/get?${params}`)

    if (!res.ok) {
      throw new Error(`Error ${res.status}: ${res.statusText}`)
    }

    const data = await res.json()

    // Verificar si hay un error en la respuesta
    if (data.error) {
      throw new Error(data.error)
    }

    site.value = data
  } catch (err) {
    console.error("Error al obtener el sitio:", err)
    error.value = err.message || "No se pudo cargar el sitio histórico"
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.fade-slide-enter-active {
  transition: all 0.4s ease-out;
}

.fade-slide-leave-active {
  transition: all 0.3s ease-in;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-5px);
}
</style>
