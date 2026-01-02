<script setup>
import { onMounted,ref } from 'vue';
import TableUserNew from '@/components/organisms/TableUserNew.vue'

import { watch } from 'vue';

import axios from 'axios'
import { useRouter } from 'vue-router';
import { useAuthStore } from '../stores/AuthStore';

const authStore = useAuthStore();


const router = useRouter();


const userDetails = ref(null);

watch(() => authStore.getSignal, async() => {
  try {
    if(authStore.getToken){
    const response = await axios.get("/api/user", {
        headers: {
          'Authorization': `Bearer ${authStore.getToken}`,
        }
    });
    if (response.data) {
      userDetails.value = response.data;
    } else {
      router.push('/login');
    }}else{
      router.push('/login');
    }
  } catch (error) {
    console.error('Error fetching user details:', error);
  }
});

onMounted(async () => {
  try {
    if(authStore.getToken){
    const response = await axios.get("/api/user", {
        headers: {
          'Authorization': `Bearer ${authStore.getToken}`,
        }
    });
    if (response.data) {
      userDetails.value = response.data;
    } else {
      router.push('/login');
    }}else{
      router.push('/login');
    }
  } catch (error) {
    console.error('Error fetching user details:', error);
  }
  
});



</script>


<template>
  <div v-if="userDetails" class="flex justify-center items-center bg-pearl p-8 h-full items-center ">
    <div class="bg-smoke rounded-2xl animate-fade-in-up shadow-lg p-10 max-w-3xl w-full text-center space-y-6">
      
      <h1 class="text-charcoal w-full text-4xl">
        Welcome back, {{ userDetails.name }}!
      </h1>
      
      <TableUserNew :userDetail="userDetails" />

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
  
