<script setup>
import { RouterLink, RouterView } from 'vue-router'
import HelloWorld from './components/HelloWorld.vue'
</script>

<template>
  <header class="leading-normal lg:flex lg:items-center lg:pr-[calc(var(--spacing-section-gap)/2)]">
    <img
      alt="Vue logo"
      class="block mx-auto mb-8 lg:m-0 lg:mr-8"
      src="@/assets/logo.svg"
      width="125"
      height="125"
    />

    <div class="lg:flex lg:items-start lg:flex-wrap">
      <HelloWorld msg="You did it!" />

      <nav class="w-full text-xs text-center mt-8 lg:text-left lg:-ml-4 lg:text-base lg:py-4 lg:mt-4">
        <RouterLink
          to="/"
          class="inline-block px-4 border-l border-gray-300 dark:border-gray-700 first:border-0 no-underline text-vt-green transition-all duration-400 p-[3px] hover:bg-vt-green-hover router-link-exact-active:text-vt-indigo dark:router-link-exact-active:text-white router-link-exact-active:hover:bg-transparent"
        >
          Home
        </RouterLink>
        <RouterLink
          to="/about"
          class="inline-block px-4 border-l border-gray-300 dark:border-gray-700 first:border-0 no-underline text-vt-green transition-all duration-400 p-[3px] hover:bg-vt-green-hover router-link-exact-active:text-vt-indigo dark:router-link-exact-active:text-white router-link-exact-active:hover:bg-transparent"
        >
          About
        </RouterLink>
      </nav>
    </div>
  </header>

  <RouterView />
</template>

<style>
/* Estilos globales para el body y la aplicación */
body {
  min-height: 100vh;
  color: var(--color-text, #2c3e50);
  background: var(--color-background, #ffffff);
  transition: color 0.5s, background-color 0.5s;
  line-height: 1.6;
  font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Fira Sans', 'Droid Sans', 'Helvetica Neue', sans-serif;
  font-size: 15px;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

@media (prefers-color-scheme: dark) {
  body {
    --color-background: #181818;
    --color-text: rgba(235, 235, 235, 0.64);
  }
}

@media (min-width: 1024px) {
  body {
    display: flex;
    place-items: center;
  }
}

#app {
  max-width: 1280px;
  margin: 0 auto;
  padding: 2rem;
  font-weight: normal;
}

@media (min-width: 1024px) {
  #app {
    display: grid;
    grid-template-columns: 1fr 1fr;
    padding: 0 2rem;
  }
}

a {
  text-decoration: none;
  color: hsla(160, 100%, 37%, 1);
  transition: 0.4s;
  padding: 3px;
}

@media (hover: hover) {
  a:hover {
    background-color: hsla(160, 100%, 37%, 0.2);
  }
}
</style>