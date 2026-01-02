<template>
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="isOpen"
        class="fixed inset-0 bg-black bg-opacity-60 z-40"
        @click.self="$emit('close')"
      ></div>
    </Transition>

    <Transition name="modal">
      <div
        v-if="isOpen"
        class="fixed inset-0 flex items-center justify-center z-50"
      >
        <div class="bg-pearl border-2 flex flex-col items-center justify-center border-red-500 p-6 rounded-xl shadow-xl  w-1/4 h-1/4  min-w-[300px] min-h-[200px] text-center">
          <h2 class="text-3xl text-red-500 font-semibold mb-4">Error</h2>
          <div class="text-lg mb-4 text-charcoal" v-html="props.message"></div>
          <button
            @click="$emit('close')"
            class="w-1/2 min-w-[100px] bg-pearl py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-pearl bg-pearl text-charcoal text-center transition duration-300"
          >
            Close
          </button>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { defineProps, defineEmits } from 'vue';

const props = defineProps({
  isOpen: Boolean,
  message: [String, Object],
});

defineEmits(['close']);
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.modal-enter-active,
.modal-leave-active {
  transition: all 0.3s ease;
}
.modal-enter-from {
  opacity: 0;
  transform: scale(0.95);
}
.modal-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
</style>
