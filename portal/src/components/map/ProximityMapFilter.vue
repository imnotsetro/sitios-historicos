<script setup>
import { ref, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

const props = defineProps({
  initialLat: {
    type: Number,
    default: -34.9215
  },
  initialLng: {
    type: Number,
    default: -57.9545
  },
  initialRadius: {
    type: Number,
    default: 10 // km
  },
  isActive: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:location', 'update:active'])

const mapContainer = ref(null)
const map = ref(null)
const circle = ref(null)
const marker = ref(null)
const isMapReady = ref(false)

const currentLat = ref(props.initialLat)
const currentLng = ref(props.initialLng)
const currentRadius = ref(props.initialRadius)

// Opciones de radio predefinidas
const radiusOptions = [
  { value: 5, label: '5 km' },
  { value: 10, label: '10 km' },
  { value: 15, label: '15 km' },
  { value: 20, label: '20 km' },
  { value: 30, label: '30 km' },
  { value: 50, label: '50 km' }
]

const initMap = async () => {
  await nextTick()

  if (!mapContainer.value) return

  // Destruir instancia anterior si existe
  if (map.value) {
    try {
      map.value.remove()
      map.value = null
      marker.value = null
      circle.value = null
    } catch (error) {
      console.warn('Error removing previous map instance:', error)
    }
  }

  try {
    // Inicializar mapa
    map.value = L.map(mapContainer.value, {
      zoomControl: true,
      attributionControl: true
    }).setView([currentLat.value, currentLng.value], 12)

    // Agregar capa de tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 19
    }).addTo(map.value)

    // Crear marcador arrastrable
    const customIcon = L.divIcon({
      className: 'custom-marker',
      html: `
        <div class="marker-pin">
          <svg class="w-8 h-8 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"></path>
          </svg>
        </div>
      `,
      iconSize: [32, 32],
      iconAnchor: [16, 32]
    })

    marker.value = L.marker([currentLat.value, currentLng.value], {
      draggable: true,
      icon: customIcon
    }).addTo(map.value)

    // Crear círculo de radio
    circle.value = L.circle([currentLat.value, currentLng.value], {
      color: '#3b82f6',
      fillColor: '#60a5fa',
      fillOpacity: 0.2,
      weight: 2,
      radius: currentRadius.value * 1000 // Convertir km a metros
    }).addTo(map.value)

    // Evento: mover marcador
    marker.value.on('dragend', function(e) {
      const position = e.target.getLatLng()
      currentLat.value = position.lat
      currentLng.value = position.lng
      updateCircle()
      emitLocation()
    })

    // Evento: click en el mapa
    map.value.on('click', function(e) {
      currentLat.value = e.latlng.lat
      currentLng.value = e.latlng.lng
      marker.value.setLatLng(e.latlng)
      updateCircle()
      emitLocation()
    })

    isMapReady.value = true

    // Ajustar vista al círculo
    setTimeout(() => {
      if (map.value && circle.value) {
        map.value.fitBounds(circle.value.getBounds(), { padding: [50, 50] })
      }
    }, 100)

  } catch (error) {
    console.error('Error initializing map:', error)
  }
}

const updateCircle = () => {
  if (circle.value && marker.value) {
    const position = marker.value.getLatLng()
    circle.value.setLatLng(position)
    circle.value.setRadius(currentRadius.value * 1000)
  }
}

const updateRadius = (newRadius) => {
  currentRadius.value = newRadius
  updateCircle()
  emitLocation()

  // Ajustar vista al nuevo círculo
  if (map.value && circle.value) {
    setTimeout(() => {
      map.value.fitBounds(circle.value.getBounds(), { padding: [50, 50] })
    }, 100)
  }
}

const emitLocation = () => {
  emit('update:location', {
    latitude: currentLat.value,
    longitude: currentLng.value,
    radius: currentRadius.value
  })
}

const resetToInitial = () => {
  currentLat.value = props.initialLat
  currentLng.value = props.initialLng
  currentRadius.value = props.initialRadius

  if (marker.value && circle.value && map.value) {
    marker.value.setLatLng([currentLat.value, currentLng.value])
    updateCircle()
    map.value.setView([currentLat.value, currentLng.value], 12)
    setTimeout(() => {
      map.value.fitBounds(circle.value.getBounds(), { padding: [50, 50] })
    }, 100)
  }

  emitLocation()
}

const centerMapOnLocation = () => {
  if (map.value && marker.value) {
    const position = marker.value.getLatLng()
    map.value.setView(position, 13)
  }
}

const toggleActive = () => {
  emit('update:active', !props.isActive)
}

// Watch para cambios en isActive
watch(() => props.isActive, async (newValue) => {
  if (newValue) {
    // Esperar y reinicializar siempre
    await nextTick()
    initMap()
  } else if (map.value) {
    // Limpiar cuando se desactiva (opcional, para liberar memoria)
    // Comentar estas líneas si prefieres mantener la instancia
    try {
      map.value.remove()
      map.value = null
      marker.value = null
      circle.value = null
      isMapReady.value = false
    } catch (error) {
      console.warn('Error cleaning map:', error)
    }
  }
})

onMounted(() => {
  if (props.isActive) {
    initMap()
  }
})

// Limpiar al destruir el componente
onBeforeUnmount(() => {
  if (map.value) {
    try {
      map.value.remove()
      map.value = null
      marker.value = null
      circle.value = null
    } catch (error) {
      console.warn('Error cleaning map on unmount:', error)
    }
  }
})
</script>

<template>
  <div class="w-full">
    <!-- Toggle button -->
    <button
      @click="toggleActive"
      type="button"
      class="w-full flex items-center justify-between p-4 text-sm font-semibold rounded-xl border-2 transition-all duration-200 mb-4"
      :class="isActive
        ? 'bg-blue-600 text-white border-blue-600 hover:bg-blue-700 shadow-lg'
        : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-200 dark:border-gray-600 dark:hover:bg-gray-700 shadow-md'"
    >
      <div class="flex items-center gap-3">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"></path>
        </svg>
        <span>Filtrar por proximidad (mapa)</span>
      </div>
      <div class="flex items-center gap-2">
        <span v-if="isActive" class="px-2 py-1 bg-white/20 rounded-lg text-xs font-bold">
          Activo
        </span>
        <svg
          class="w-5 h-5 transition-transform duration-200"
          :class="{ 'rotate-180': isActive }"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          viewBox="0 0 24 24"
        >
          <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"></path>
        </svg>
      </div>
    </button>

    <!-- Map container -->
    <transition
      enter-active-class="transition-all duration-300 ease-out"
      leave-active-class="transition-all duration-200 ease-in"
      enter-from-class="opacity-0 -translate-y-4"
      enter-to-class="opacity-100 translate-y-0"
      leave-from-class="opacity-100 translate-y-0"
      leave-to-class="opacity-0 -translate-y-4"
    >
      <div v-if="isActive" class="space-y-4">
        <!-- Controles del mapa -->
        <div class="bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-900/20 dark:to-blue-800/10 rounded-xl p-4 border-2 border-blue-200 dark:border-blue-800">
          <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <!-- Selector de radio -->
            <div class="flex-1 w-full sm:w-auto">
              <label class="block text-xs font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2">
                <svg class="w-4 h-4 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"></path>
                </svg>
                Radio de búsqueda
              </label>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="option in radiusOptions"
                  :key="option.value"
                  @click="updateRadius(option.value)"
                  type="button"
                  class="px-4 py-2 text-sm font-semibold rounded-lg transition-all duration-200 transform hover:scale-105"
                  :class="currentRadius === option.value
                    ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/50'
                    : 'bg-white text-gray-700 border border-gray-300 hover:bg-blue-50 hover:border-blue-400 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:bg-gray-700'"
                >
                  {{ option.label }}
                </button>
              </div>
            </div>

            <!-- Botones de acción -->
            <div class="flex gap-2 w-full sm:w-auto">
              <button
                @click="centerMapOnLocation"
                type="button"
                class="flex-1 sm:flex-none px-4 py-2 bg-white dark:bg-gray-700 text-gray-700 dark:text-gray-300 text-sm font-semibold rounded-lg border border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-600 transition-all duration-200 flex items-center justify-center gap-2"
                title="Centrar mapa"
              >
                <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                </svg>
                <span class="sm:hidden">Centrar</span>
              </button>
              <button
                @click="resetToInitial"
                type="button"
                class="flex-1 sm:flex-none px-4 py-2 bg-white dark:bg-gray-700 text-gray-700 dark:text-gray-300 text-sm font-semibold rounded-lg border border-gray-300 dark:border-gray-600 hover:bg-gray-50 dark:hover:bg-gray-600 transition-all duration-200 flex items-center justify-center gap-2"
                title="Restablecer ubicación"
              >
                <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                </svg>
                <span class="sm:hidden">Restablecer</span>
              </button>
            </div>
          </div>

          <!-- Información de ubicación actual -->
          <div class="mt-4 pt-4 border-t border-blue-300 dark:border-blue-700">
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs">
              <div class="flex items-center gap-2 text-gray-700 dark:text-gray-300">
                <svg class="w-4 h-4 text-blue-600 dark:text-blue-400" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"></path>
                </svg>
                <span class="font-semibold">Lat:</span>
                <span class="font-mono">{{ currentLat.toFixed(4) }}</span>
              </div>
              <div class="flex items-center gap-2 text-gray-700 dark:text-gray-300">
                <svg class="w-4 h-4 text-blue-600 dark:text-blue-400" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"></path>
                </svg>
                <span class="font-semibold">Lng:</span>
                <span class="font-mono">{{ currentLng.toFixed(4) }}</span>
              </div>
              <div class="flex items-center gap-2 text-gray-700 dark:text-gray-300">
                <svg class="w-4 h-4 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"></path>
                </svg>
                <span class="font-semibold">Radio:</span>
                <span class="font-mono">{{ currentRadius }} km</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Instrucciones -->
        <div class="bg-gradient-to-r from-amber-50 to-amber-100 dark:from-amber-900/20 dark:to-amber-800/10 border-2 border-amber-200 dark:border-amber-800 rounded-xl p-4">
          <div class="flex items-start gap-3">
            <svg class="w-5 h-5 text-amber-600 dark:text-amber-400 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"></path>
            </svg>
            <div class="flex-1">
              <p class="text-sm font-semibold text-amber-900 dark:text-amber-300 mb-2">
                ¿Cómo usar el filtro de proximidad?
              </p>
              <ul class="text-xs text-amber-800 dark:text-amber-400 space-y-1">
                <li class="flex items-start gap-2">
                  <span class="text-amber-600 dark:text-amber-500">•</span>
                  <span><strong>Arrastra el marcador</strong> azul para cambiar la ubicación de búsqueda</span>
                </li>
                <li class="flex items-start gap-2">
                  <span class="text-amber-600 dark:text-amber-500">•</span>
                  <span><strong>Haz clic en el mapa</strong> para mover rápidamente el marcador</span>
                </li>
                <li class="flex items-start gap-2">
                  <span class="text-amber-600 dark:text-amber-500">•</span>
                  <span><strong>Selecciona el radio</strong> de búsqueda usando los botones superiores</span>
                </li>
                <li class="flex items-start gap-2">
                  <span class="text-amber-600 dark:text-amber-500">•</span>
                  <span>Haz clic en <strong>"Aplicar filtros"</strong> para ver los sitios dentro del área</span>
                </li>
              </ul>
            </div>
          </div>
        </div>

        <!-- Mapa -->
        <div class="rounded-xl overflow-hidden shadow-2xl border-4 border-gray-200 dark:border-gray-700 bg-gray-100 dark:bg-gray-800">
          <div
            ref="mapContainer"
            class="w-full h-64 sm:h-80 md:h-96 lg:h-[28rem]"
          ></div>
        </div>
      </div>
    </transition>
  </div>
</template>

<style scoped>
/* Estilos personalizados para el marcador */
:deep(.custom-marker) {
  background: transparent;
  border: none;
}

:deep(.marker-pin) {
  filter: drop-shadow(0 4px 6px rgba(0, 0, 0, 0.3));
  animation: bounce 2s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

/* Estilos para el popup de Leaflet */
:deep(.leaflet-popup-content-wrapper) {
  border-radius: 0.75rem;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
}

:deep(.leaflet-popup-content) {
  margin: 1rem;
  font-size: 0.875rem;
}

/* Estilos para los controles de zoom */
:deep(.leaflet-control-zoom) {
  border: 2px solid #e5e7eb !important;
  border-radius: 0.75rem !important;
  overflow: hidden;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

:deep(.leaflet-control-zoom a) {
  color: #374151 !important;
  font-weight: bold;
  transition: all 0.2s;
}

:deep(.leaflet-control-zoom a:hover) {
  background-color: #3b82f6 !important;
  color: white !important;
}

/* Dark mode para controles */
@media (prefers-color-scheme: dark) {
  :deep(.leaflet-control-zoom) {
    border-color: #4b5563 !important;
  }

  :deep(.leaflet-control-zoom a) {
    background-color: #374151 !important;
    color: #e5e7eb !important;
  }

  :deep(.leaflet-control-zoom a:hover) {
    background-color: #3b82f6 !important;
  }
}
</style>
