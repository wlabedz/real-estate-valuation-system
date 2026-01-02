<script setup>
import { ref, onMounted } from 'vue'
import ErrorModal from '@/components/molecules/ErrorModal.vue'
import axios from 'axios'
import { useAuthStore } from '../stores/AuthStore'
const activationSuccess = ref(false)
const activationError = ref(null)
const isModalOpen = ref(false)
const modalError = ref('')
import * as jwtDecode from 'jwt-decode'
import { useRouter } from 'vue-router'
import { useToastStore } from '@/stores/ToastStore'

const toastStore = useToastStore();

function getQueryParam(param) {
  const urlParams = new URLSearchParams(window.location.search)
  return urlParams.get(param)
}

const router = useRouter()
const authStore = useAuthStore();

const activateAccount = async (token) => {
  try {
    const token = ref(getQueryParam('token'));

    const body = {
        token: token.value || token
    }

    const response = await axios.post('/api/auth/activate', body)

    activationSuccess.value = true

    const auToken = response.data.accessToken;
    authStore.setToken(auToken);

    const decodedToken = jwtDecode.jwtDecode(auToken);
    const roles = decodedToken.roles || [];
    if(roles.includes('ADMIN')){
      authStore.setRole('ADMIN');
    }else{
      authStore.setRole('USER');
    };

    toastStore.setMessage('Successfully activated the account!');
    toastStore.toggleVisibility();
    
    setTimeout(() => {
      router.push('/');
    }, 3000);

  } catch (error) {
    modalError.value = error.response?.data || 'An error occurred while activating your account.'
    console.error('Error activating account:', error)
    isModalOpen.value = true
  }
}

function closeModal() {
  isModalOpen.value = false
  modalError.value = ''
  router.push('/')
}

onMounted(() => {
  const token = getQueryParam('token')
  if (token) {
    activateAccount(token)
  } else {
    modalError.value = 'No activation token found in URL.'
    isModalOpen.value = true
  }
})
</script>

<template>
  <div class="bg-pearl h-full flex flex-col items-center justify-center px-4 py-10 space-y-10">
    <div class="bg-smoke p-10 rounded-2xl shadow-xl max-w-2xl w-full animate-fade-in-up text-center">
      <h1 class="text-4xl text-charcoal font-semibold">Welcome!</h1>
      <p v-if="activationSuccess" class="text-graphite text-lg mt-6">
        Thank you for activating your account. You will be redirected to the homepage shortly.
      </p>
      <p v-else class="text-graphite text-lg mt-6">
        Activating your account, please wait...
      </p>
    </div>

    <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />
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
