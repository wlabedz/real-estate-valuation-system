<template>
    <RouterLink to="/register">
      <button class="w-[400px] bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300">
        {{props.text}}
      </button>
    </RouterLink>
  </template>


  <script setup>
  import { RouterLink } from 'vue-router';
  import { defineProps } from 'vue';

  const props = defineProps({
    text: {
      type: String,
      default: 'Sign up'
    }
  });
  </script>
  