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
import { ValidationError, object, string } from 'yup'
import LoginButton from '../components/molecules/LoginButton.vue'

const loading = ref(false)
const toastStore = useToastStore();

function getQueryParam(param) {
  const urlParams = new URLSearchParams(window.location.search)
  return urlParams.get(param)
}

const schema = object({
  newPassword: string()
      .min(8, "Password should contain at least 8 characters")
      .max(12, "Password should not exceed 12 characters")
      .matches(
        /^(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).+$/,
        "Password should contain at least one special sign and capital letter"
      )
      .required("Password is required")
})

const router = useRouter()
const authStore = useAuthStore();
const newPassword = ref('');

const resetPassword = async () => {
  loading.value = true;
  try {
    const token = ref(getQueryParam('token'));

    const body = {
        token: token.value || token,
        newPassword: newPassword.value
    }

    const fields = [
      { name: 'newPassword', value: newPassword.value }
    ];

    for (const field of fields) {
      await schema.fields[field.name].validate(field.value);
    }

    await axios.post('/api/auth/reset', body)

    activationSuccess.value = true
    loading.value = false;
  } catch (error) {
    loading.value = false;
      if (error instanceof ValidationError) {
        modalError.value = error.message;
        isModalOpen.value = true;
      }
      else if (axios.isAxiosError(error)) {
        if (error.response && error.response.data) {
          modalError.value = error.response.data;
        } else {
          modalError.value = error.message;
        }
        isModalOpen.value = true;
      } else {
        modalError.value = `Error: ${error.message}`;
        isModalOpen.value = true;
      }
  }
}

function closeModal() {
  isModalOpen.value = false
  modalError.value = ''
}

onMounted(() => {
  const token = getQueryParam('token')
  if (!token) {
    modalError.value = 'No activation token found in URL.'
    isModalOpen.value = true
  }
})
</script>

<template>
  <div class="bg-pearl h-full flex flex-col items-center justify-center px-4 py-10 space-y-10">
    <div v-if="!activationSuccess" class="bg-smoke p-10 rounded-2xl shadow-xl max-w-2xl w-full animate-fade-in-up text-center">
      <h1 class="text-4xl text-charcoal w-full">Reset your password</h1>
      <p class="text-graphite text-lg mt-6">
        Provide a new password to reset your account password.
      </p>

      <div class="flex items-center justify-center ">
        <form class="p-6 rounded w-full max-w-md space-y-4">
          <div class="mb-2">
            <label for="new_password" class="block !flex !justify-start text-sm font-medium text-charcoal mb-1">New password</label>
            <input
              type="password"
              id="new_password"
              v-model="newPassword"
              class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
              placeholder="" required
            />
          </div>
          <button type="submit" :disabled="loading" @click.prevent="resetPassword" class="w-[400px] bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300">
            <span v-if="loading">Loading...</span>
            <span v-else>Submit</span>
          </button>
        </form>
      </div>
    </div>
    <div v-else class="bg-smoke p-10 rounded-2xl shadow-xl max-w-2xl w-full animate-fade-in-up text-center">
      <h1 class="text-4xl text-charcoal w-full">Password successfully reset</h1>
      <p class="text-graphite text-lg mt-2 mb-6">
        Sign in with your new password to access your account.
      </p>
      <LoginButton text="Sign in" />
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
