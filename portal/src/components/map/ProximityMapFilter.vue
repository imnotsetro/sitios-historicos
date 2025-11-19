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
const radiusOptions = [5, 10, 15, 20, 30, 50]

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
    // Inicializar mapa sin controles innecesarios
    map.value = L.map(mapContainer.value, {
      zoomControl: true,
      attributionControl: false, // Removido
      scrollWheelZoom: true,
      doubleClickZoom: true,
      boxZoom: false, // Removido
      keyboard: false // Removido
    }).setView([currentLat.value, currentLng.value], 12)

    // Agregar capa de tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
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
      radius: currentRadius.value * 1000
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
        map.value.fitBounds(circle.value.getBounds(), { padding: [30, 30] })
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
      map.value.fitBounds(circle.value.getBounds(), { padding: [30, 30] })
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

const toggleActive = () => {
  emit('update:active', !props.isActive)
}

// Watch para cambios en isActive
watch(() => props.isActive, async (newValue) => {
  if (newValue) {
    await nextTick()
    initMap()
  } else if (map.value) {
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
    <!-- Toggle button compacto -->
    <button
      @click="toggleActive"
      type="button"
      class="w-full flex items-center justify-between p-3 text-xs font-semibold rounded-lg border-2 transition-all duration-200 mb-3"
      :class="isActive
        ? 'bg-blue-600 text-white border-blue-600 hover:bg-blue-700 shadow-lg'
        : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-200 dark:border-gray-600 dark:hover:bg-gray-700 shadow-md'"
    >
      <div class="flex items-center gap-2">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"></path>
        </svg>
        <span>Proximidad</span>
      </div>
      <div class="flex items-center gap-2">
        <span v-if="isActive" class="px-2 py-0.5 bg-white/20 rounded text-[10px] font-bold">
          {{ currentRadius }}km
        </span>
        <svg
          class="w-4 h-4 transition-transform duration-200"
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
      <div v-if="isActive" class="space-y-3">
        <!-- Selector de radio compacto -->
        <div class="bg-gradient-to-br from-black-50 to-blue-100 dark:from-blue-900/20 dark:to-blue-800/10 rounded-lg p-3 border-2 border-blue-200 dark:border-blue-800">
          <label class="block text-[10px] font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-1.5">
            <svg class="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"></path>
            </svg>
            Radio de búsqueda
          </label>
          <div class="flex flex-wrap gap-1.5">
            <button
              v-for="radius in radiusOptions"
              :key="radius"
              @click="updateRadius(radius)"
              type="button"
              class="px-3 py-1.5 text-xs font-bold rounded-md transition-all duration-200 transform hover:scale-105"
              :class="currentRadius === radius
                ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/50'
                : 'bg-white text-gray-700 border border-gray-300 hover:bg-blue-50 hover:border-blue-400 dark:bg-gray-800 dark:text-gray-300 dark:border-gray-600 dark:hover:bg-gray-700'"
            >
              {{ radius }}km
            </button>
          </div>
        </div>

        <!-- Instrucciones compactas -->
        <div class="bg-gradient-to-r from-amber-50 to-amber-100 dark:from-amber-900/20 dark:to-amber-800/10 border border-amber-200 dark:border-amber-800 rounded-lg p-2.5">
          <p class="text-[10px] text-amber-800 dark:text-amber-400 leading-relaxed">
            <strong>Arrastra el marcador</strong> o <strong>haz clic en el mapa</strong> para cambiar la ubicación. Luego aplica los filtros.
          </p>
        </div>

        <!-- Mapa -->
        <div class="rounded-lg overflow-hidden shadow-xl border-2 border-gray-200 dark:border-gray-700 bg-gray-100 dark:bg-gray-800">
          <div
            ref="mapContainer"
            class="w-full h-56"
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

/* Estilos para los controles de zoom */
:deep(.leaflet-control-zoom) {
  border: 2px solid #e5e7eb !important;
  border-radius: 0.5rem !important;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

:deep(.leaflet-control-zoom a) {
  width: 26px !important;
  height: 26px !important;
  line-height: 26px !important;
  color: #374151 !important;
  font-size: 16px !important;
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

/* Ocultar el logo de Leaflet */
:deep(.leaflet-control-attribution) {
  display: none !important;
}
</style>
