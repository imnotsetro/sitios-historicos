<script setup>
defineProps({
  msg: {
    type: String,
    required: true,
  },
})
</script>

<template>
  <div class="text-center lg:text-left">
    <h1 class="text-vt-green font-medium text-[2.6rem] relative -top-[10px]">
      {{ msg }}
    </h1>
    <h3 class="text-xl lg:mx-8">
      You've successfully created a project with
      <a href="https://vite.dev/" target="_blank" rel="noopener">Vite</a> +
      <a href="https://vuejs.org/" target="_blank" rel="noopener">Vue 3</a>.
    </h3>
  </div>
</template>