<template>
  <div class="bg-pearl h-full flex flex-col items-center justify-center px-4 py-10 space-y-10">
    <div class="bg-smoke p-10 rounded-2xl shadow-xl max-w-2xl w-full animate-fade-in-up text-center">
      <h1 class="text-4xl text-charcoal font-semibold">Your account has been created!</h1>
      <p class="text-graphite text-lg mt-6">
        Please check your email inbox and click the activation link we just sent you to get started.
      </p>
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
