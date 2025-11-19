<template>
  <div class="max-w-3xl w-full">
    <div class="relative">
      <div class="absolute -inset-1 bg-[linear-gradient(to_right,rgb(59,130,246),rgb(147,51,234),rgb(236,72,153))] rounded-3xl blur-2xl opacity-30"></div>

      <div class="relative bg-white/70 dark:bg-gray-900/70 backdrop-blur-2xl rounded-3xl shadow-2xl border border-white/50 dark:border-gray-700/50 overflow-hidden">
        <div class="absolute top-0 left-0 right-0 h-1 bg-[linear-gradient(to_right,rgb(59,130,246),rgb(147,51,234),rgb(236,72,153))]"></div>

        <div class="p-16 text-center space-y-8">
          <div class="inline-flex items-center justify-center w-28 h-28 rounded-full bg-[linear-gradient(135deg,rgb(99,102,241),rgb(168,85,247))] shadow-[0_20px_60px_-15px_rgba(99,102,241,0.5)] relative">
            <div class="absolute inset-0 rounded-full bg-[linear-gradient(to_bottom,rgba(255,255,255,0.3),transparent)] opacity-50"></div>
            <font-awesome-icon icon="fa-solid fa-tools" class="text-white text-5xl relative z-10" />
          </div>

          <div class="space-y-4">
            <h1 class="text-5xl font-bold text-gray-900 dark:text-white tracking-tight">
              Estamos en Mantenimiento
            </h1>
            <p class="text-xl text-gray-600 dark:text-gray-300 leading-relaxed max-w-xl mx-auto">
              {{ maintenanceMessage }}
            </p>
          </div>

          <div class="pt-6 flex items-center justify-center gap-2">
            <span class="w-3 h-3 bg-blue-500 rounded-full animate-bounce shadow-lg"></span>
            <span class="w-3 h-3 bg-purple-500 rounded-full animate-bounce [animation-delay:0.2s] shadow-lg"></span>
            <span class="w-3 h-3 bg-pink-500 rounded-full animate-bounce [animation-delay:0.4s] shadow-lg"></span>
          </div>

          <div v-if="timeLeft <= 0" class="inline-block">
            <p class="text-sm text-gray-500 dark:text-gray-400 font-medium">
              Reintentando...
            </p>
          </div>
          <div v-else>
            <p class="text-sm text-gray-500 dark:text-gray-400 font-medium">
              Reintentando conexión en
              <span class="font-bold text-blue-600 dark:text-blue-400 tabular-nums">
              {{ timeLeft }}
            </span>
              segundos...
            </p>
          </div>
        </div>

        <div class="absolute bottom-0 left-0 right-0 h-px bg-[linear-gradient(to_right,transparent,rgb(59,130,246),rgb(147,51,234),transparent)]"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';

const props = defineProps({
  maintenanceMessage: {
    type: String,
    required: true,
  },
});

// Estado para el tiempo restante
const timeLeft = ref(30);
let intervalId = null;

onMounted(() => {
  intervalId = setInterval(() => {
    if (timeLeft.value > 0) {
      timeLeft.value--;
    } else {
      // Cuando llega a 0, recarga la página
      window.location.reload();
    }
  }, 1000); // Ejecutar cada 1 segundo
});

// Limpieza del intervalo si el componente se destruye antes de recargar
onUnmounted(() => {
  if (intervalId) clearInterval(intervalId);
});
</script>