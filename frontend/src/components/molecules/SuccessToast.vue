<template>
  <Teleport to="body">
    <Transition name="toast">
      <div
        v-if="props.isVisible"
        class="fixed top-16 left-1/2 transform -translate-x-1/2 bg-my-green text-white px-6 py-3 rounded-xl shadow-lg z-50 text-lg font-medium"
      >
        {{ props.message }}
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const props = defineProps({
isVisible: Boolean,
  message: String,
  duration: {
    type: Number,
    default: 2500
  }
});

</script>

<style scoped>
.toast-enter-active,
.toast-leave-active {
  transition: all 0.4s ease;
}
.toast-enter-from {
  opacity: 0;
  transform: translateY(-10px) scale(0.98);
}
.toast-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.98);
}
</style>
