<script setup>
import {RouterLink} from 'vue-router';
</script>

<template>
    <section class="text-charcoal text-center flex flex-col justify-center items-center h-full">
      <h1 class="text-6xl font-bold mb-4">404 Not Found</h1>
      <p class="text-xl mb-5">This page does not exist</p>
      <RouterLink
        to="/"
        class="w-[200px] bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300"
      >Go Back</RouterLink
      >
    </section>
</template>