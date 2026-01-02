<script setup>
import RegisterForm from '@/components/organisms/RegisterForm.vue';
import { defineEmits } from 'vue';
import { useRouter } from 'vue-router';
import LoginButton from '@/components/molecules/LoginButton.vue';

const emit = defineEmits(['register']);
const router = useRouter(); 

import { useToastStore } from '@/stores/ToastStore';
</script>



<template>
  <div class="flex justify-center items-center bg-pearl p-8 h-full items-center ">
    <div class="bg-smoke rounded-2xl animate-fade-in-up shadow-lg p-10 max-w-3xl w-full text-center space-y-6">
      
      <h1 class="text-charcoal w-full text-4xl">
        Sign up for our service
      </h1>
      
      <RegisterForm />

      <hr class="my-4 mx-auto w-[400px] border-t border-charcoal" />

      <div class="text-graphite text-xl py-3 mb-4">
        Already have an account?
      </div>

      <LoginButton />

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
@keyframes bgMove {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

</style>
  

  

