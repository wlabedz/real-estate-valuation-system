<script setup>
import LoginForm from '@/components/organisms/LoginForm.vue';
import RegisterButton from '@/components/molecules/RegisterButton.vue'


</script>

<template>
  <div class="flex justify-center items-center bg-pearl p-8 h-full items-center ">
    <div class="bg-smoke rounded-2xl animate-fade-in-up shadow-lg p-10 max-w-3xl w-full text-center space-y-6">
      
      <h1 class="text-charcoal w-full text-4xl">
        Log in to our service
      </h1>
      
      <LoginForm />
      
      <RouterLink to="/forgot" class="w-full text-charcoal hover:underline text-sm mt-2 transition duration-300">
        Forgot your password?
      </RouterLink>

      <hr class="my-4 mx-auto w-[400px] border-t border-charcoal" />

      <div class="text-graphite text-xl py-3 mb-4">
        Don't have an account?
      </div>

      <RegisterButton />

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

.bg-zen {
  background: linear-gradient(-45deg, #ece9e3, #f5f5f4, #d7cdb8, #ece9e3);
  background-size: 400% 400%;
  animation: bgMove 15s ease infinite;
}
</style>
  
