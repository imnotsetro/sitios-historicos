<template>
  <div class="min-h-screen dark:bg-gray-950">
    <div v-if="isMaintenanceMode" class="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 dark:from-gray-900 dark:via-slate-900 dark:to-gray-950 px-4">
      <MaintenanceMode :maintenanceMessage="maintenanceMessage" />
    </div>

    <template v-else>
      <Navbar />
      <RouterView />
      <footer class="border-t border-slate-200 dark:border-slate-700">
        <div class="container mx-auto px-4 py-12">
          <div class="grid grid-cols-1 md:grid-cols-3 gap-10">
            <div class="space-y-4">
              <div class="h-4 bg-slate-300 dark:bg-slate-700 rounded-full w-32 animate-pulse"></div>
              <div class="h-3 bg-slate-200 dark:bg-slate-800 rounded-full w-24 animate-pulse [animation-delay:200ms]"></div>
              <div class="h-3 bg-slate-200 dark:bg-slate-800 rounded-full w-28 animate-pulse [animation-delay:400ms]"></div>
            </div>

            <div class="space-y-4">
              <div class="h-4 bg-slate-300 dark:bg-slate-700 rounded-full w-24 animate-pulse"></div>
              <div class="h-3 bg-slate-200 dark:bg-slate-800 rounded-full w-20 animate-pulse [animation-delay:200ms]"></div>
            </div>

            <div class="space-y-4">
              <div class="h-4 bg-slate-300 dark:bg-slate-700 rounded-full w-full animate-pulse"></div>
              <div class="h-3 bg-slate-200 dark:bg-slate-800 rounded-full w-full animate-pulse [animation-delay:200ms]"></div>
            </div>
          </div>
        </div>
      </footer>
    </template>
  </div>
</template>

<script setup>
import Navbar from "@/components/navigation/Navbar.vue";
import { useAuthStore } from "@/stores";
import { storeToRefs } from "pinia";
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';
import MaintenanceMode from "@/views/MaintenanceMode.vue";
import {apiService} from "@/api.js";

const authStore = useAuthStore();
const router = useRouter();

const { isLoggedIn, user , isLoading} = storeToRefs(authStore);

const isMaintenanceMode = ref(false);
const maintenanceMessage = ref();

const checkMaintenance = async () => {
  try {
    const response = await apiService.get('api/feature-flags/maintenance-mode');
    isMaintenanceMode.value = response.data.active;
    maintenanceMessage.value = response.data.message;
  } catch (error) {
    console.error('Error checking maintenance mode:', error);
  }
};

onMounted(() => {
  authStore.check();
  checkMaintenance();
});

router.beforeEach(async (to, from, next) => {
  await checkMaintenance();
  next();
});
</script>
