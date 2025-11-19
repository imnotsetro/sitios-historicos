<template>
  <div class="min-h-dvh dark:bg-gray-950 flex flex-col">

    <div v-if="isMaintenanceMode" class="min-h-dvh flex items-center justify-center bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 dark:from-gray-900 dark:via-slate-900 dark:to-gray-950 px-4">
      <MaintenanceMode :maintenanceMessage="maintenanceMessage" />
    </div>

    <template v-else-if="!checkingMaintenance">
      <Navbar />

      <div class="flex-1 h-full">
        <RouterView />
      </div>

      <Footer />
    </template>
  </div>
</template>

<script setup>
import Navbar from "@/components/navigation/Navbar.vue";
import { useAuthStore } from "@/stores";
import { storeToRefs } from "pinia";
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import MaintenanceMode from "@/views/MaintenanceMode.vue";
import {apiService} from "@/api.js";
import Footer from "@/components/Footer.vue";

const authStore = useAuthStore();
const router = useRouter();

const { isLoggedIn, user , isLoading} = storeToRefs(authStore);

const isMaintenanceMode = ref(false);
const maintenanceMessage = ref();
const checkingMaintenance = ref(true);

const checkMaintenance = async () => {
  try {
    checkingMaintenance.value = true;
    const response = await apiService.get('api/feature-flags/maintenance-mode');
    isMaintenanceMode.value = response.data.active;
    maintenanceMessage.value = response.data.message;
  } catch (error) {
    console.error('Error checking maintenance mode:', error);
  } finally {
    checkingMaintenance.value = false;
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
