<script setup>
import Logo from '@/assets/images/logo_nestimate_inv.png';
import { Mail, Phone, MapPin } from 'lucide-vue-next'
import QuestionForm from '../components/organisms/QuestionForm.vue';
</script>

<template>
  <div class="bg-pearl h-full flex flex-col items-center justify-center px-4 py-10 space-y-10">
    <div class="bg-smoke p-10 rounded-2xl shadow-xl max-w-2xl w-full animate-fade-in-up">
      <div class="flex flex-col items-center space-y-6 text-center">
        <h1 class="text-4xl text-charcoal font-semibold">Contact Us</h1>
        <p class="text-graphite text-lg">
          Have questions? Get in touch and we’ll get back to you as soon as possible.
        </p>

        <div class="space-y-4 text-left w-full">
          <div class="flex items-center space-x-4">
            <Mail class="text-charcoal" />
            <span class="text-charcoal text-md">
              <a href="mailto:nestimate@gmail.com" class="hover:underline">nestimate.sa@gmail.com</a>
            </span>
          </div>
          <div class="flex items-center space-x-4">
            <Phone class="text-charcoal" />
            <span class="text-charcoal text-md">
              <a href="tel:+48667768459" class="hover:underline">+48 667 768 459</a>
            </span>
          </div>
          <div class="flex items-center space-x-4">
            <MapPin class="text-charcoal" />
            <span class="text-charcoal text-md">
              ul. Świętokrzyska 10/10, 00-102 Warsaw, Poland
            </span>
          </div>
        </div>
      </div>
      <hr class="my-8 border-charcoal" />
      <QuestionForm />
    </div>

    
  </div>
</template>

<style scoped>
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateX(-120px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in-up {
  animation: fadeInUp 1.0s ease-out both;
}
</style>
