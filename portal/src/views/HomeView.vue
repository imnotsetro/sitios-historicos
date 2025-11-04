<template>
  <main>
    <TheWelcome />
      <div class="login-container">
        <button @click="loginWithGoogle">Login con Google</button>
      </div>
  </main>
</template>

<script setup lang="ts">
import TheWelcome from '../components/TheWelcome.vue'
const loginWithGoogle = () => {
  // Redirige al backend Flask para iniciar OAuth con Google
  window.location.href = import.meta.env.VITE_API_URL + "/auth/google";
};
console.log("HomeView cargado");
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
}
button {
  padding: 10px 20px;
  margin-top: 20px;
  font-size: 16px;
  cursor: pointer;
  background-color: #4285f4; /* azul Google */
  color: white;
  border: none;
  border-radius: 4px;
}
button:hover {
  background-color: #357ae8;
}

</style>
