<template>
  <h1 v-if="!successfullySent" class="text-charcoal w-full text-4xl">
        Forgot your password?
  </h1>
  <h1 v-else class="text-charcoal w-full text-4xl">
        A password reset link has been sent to your email!
      </h1>
  <div class="flex items-center justify-center !mt-2">
    <form v-if="!successfullySent" class="p-6 rounded w-full max-w-md space-y-4">
      <div class="mb-2">
        <label for="email" class="block !flex !justify-start text-sm font-medium text-charcoal mb-1">Your email</label>
        <input
          type="text"
          id="email"
          v-model="email"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': isError}"
          class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>
      <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />
      <button type="submit" :disabled="loading" @click.prevent="handleSubmit" class="w-[400px] bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300">
        <span v-if="loading">Loading...</span>
        <span v-else>Send reset link</span>
      </button>
    </form>
    <div v-else>
      <p class="text-graphite text-md mt-6">
        Please check your email inbox and follow the instructions to reset your password.
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import axios from 'axios';
import ErrorModal from '@/components/molecules/ErrorModal.vue';
import { useAuthStore } from '@/stores/AuthStore';
import { useRouter } from 'vue-router';
import { object, string , ValidationError} from 'yup';
import { useToastStore } from '@/stores/ToastStore';

const toastStore = useToastStore();

const successfullySent = ref(false);
const email = ref('');

const schema = object({
  email: string().required("Provide your email").email("Email must be valid")
});


const authStore = useAuthStore();
const router = useRouter(); 
const isModalOpen = ref(false); 
const modalError = ref(''); 


const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
}

const loading = ref(false);


const handleSubmit = async () => {
  loading.value = true;
  try {
    const fields = [
      { name: 'email', value: email.value }
    ];

    for (const field of fields) {
      await schema.fields[field.name].validate(field.value);
    }

    const newEmail = {
      mail: email.value
    }
    const response =  await axios.post('/api/auth/forgot-password', newEmail);
    successfullySent.value = true;
    loading.value = false;
    }catch (error) {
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
      console.error('Error during password reset:', error);
  }
};
</script>

<style scoped>
.label {
  @apply flex mb-1 text-sm font-medium justify-start  text-charcoal;
}
</style>