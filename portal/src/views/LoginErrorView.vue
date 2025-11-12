<template>
  <div class="login-error">
    <h2>Error al iniciar sesión</h2>
    <p>{{ errorMessage }}</p>
    <router-link to="/">Volver al inicio</router-link>
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'

const route = useRoute()

// Captura el query param "error" enviado desde Flask
const errorMessage = route.query.error === 'oauth'
  ? 'No se pudo iniciar sesión con Google. Por favor, inténtalo de nuevo.'
  : 'Ocurrió un error desconocido.'
</script>

<style scoped>
.login-error {
  text-align: center;
  margin-top: 2rem;
}
</style>
