<script setup>
import logo from '@/assets/images/logo_nestimate_inv.png';
const currentYear = new Date().getFullYear();
</script>

<template>
  <footer class="bg-charcoal text-driftwood px-8 py-6">
    <div
      class="max-w-7xl mx-auto flex flex-col sm:flex-row justify-between items-center gap-6"
    >
      <div class="flex flex-col items-center sm:items-start">
        <picture>
          <source :srcset="logo" type="image/webp" />
          <img
            class="max-h-12 h-auto w-auto"
            :src="logo"
            alt="Logo"
            loading="lazy"
          />
        </picture>
        <p class="mt-2 text-sm text-pearl select-none">
          © {{ currentYear }} Nestimate. All Rights Reserved.
        </p>
      </div>

      <nav
        class="flex flex-wrap justify-center sm:justify-end gap-x-8 gap-y-2 text-pearl text-sm"
        aria-label="Footer navigation"
      >
        <RouterLink
          to="/about"
          class="hover:underline transition duration-200"
          >About Us</RouterLink
        >
        <RouterLink
          to="/rules"
          class="hover:underline transition duration-200"
          >Terms of Service</RouterLink
        >
        <RouterLink
          to="/contact"
          class="hover:underline transition duration-200"
          >Contact</RouterLink
        >
      </nav>
    </div>
  </footer>
</template>
