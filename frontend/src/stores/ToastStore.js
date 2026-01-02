import { defineStore } from "pinia";
import { ref, computed } from "vue";

export const useToastStore = defineStore("toast", () => {
  const isVisible = ref(false);
  const message = ref(null);
  
  const getVisibility = computed(() => isVisible.value);
  const toggleVisibility = () => {
    isVisible.value = !isVisible.value;
    setTimeout(() => {
      isVisible.value = false;
    },2500); 
  }

  const getMessage = computed(() => message.value);
  const setMessage = (newMessage) => {
    message.value = newMessage
  }

  return {
    isVisible,
    message,
    getVisibility,
    toggleVisibility,
    getMessage,
    setMessage
  };
});