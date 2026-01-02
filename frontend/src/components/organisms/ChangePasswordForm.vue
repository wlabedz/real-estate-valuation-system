<template>
  <div class="flex items-center justify-center ">
    <form class="p-6 rounded w-full max-w-md space-y-4">
      <div class="mb-2">
        <label for="old_password" class="block !flex !justify-start text-sm font-medium text-charcoal mb-1">Current password</label>
        <input
          type="password"
          id="old_password"
          v-model="old_password"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': isError}"
          class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>
      
      <div class="mt-2 mb-2">
        <label for="new_password" class="block !flex !justify-start text-sm font-medium text-charcoal mb-1">New password</label>
        <input
          type="password"
          id="new_password"
          v-model="new_password"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': isError}"
          class="border border-charcoal p-2 w-full rounded focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>
      <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />
      <button type="submit" @click.prevent="handleSubmit" class="w-[400px] bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300">Submit</button>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import axios from 'axios';
import mark from '@/assets/images/exc_mark.png';
import ErrorModal from '@/components/molecules/ErrorModal.vue';
import { useAuthStore } from '@/stores/AuthStore';
import * as jwtDecode from 'jwt-decode';
import { useRouter } from 'vue-router';
import { object, string , ValidationError} from 'yup';
import { useToastStore } from '@/stores/ToastStore';

const toastStore = useToastStore();


const schema = object({
  old_password: string().required("Old password is required"),
  new_password: string()
      .min(8, "Password should contain at least 8 characters")
      .max(12, "Password should not exceed 12 characters")
      .matches(
        /^(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).+$/,
        "Password should contain at least one special sign and capital letter"
      )
      .required("Password is required")
});


const authStore = useAuthStore();
const router = useRouter(); 
const isModalOpen = ref(false); 
const modalError = ref(''); 


const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
}


const old_password = ref('');
const new_password = ref('');

const handleSubmit = async () => {
  
  try {
    const fields = [
      { name: 'old_password', value: old_password.value },
      { name: 'new_password', value: new_password.value }
    ];

    for (const field of fields) {
      await schema.fields[field.name].validate(field.value);
    }

    const newPassword = {
      oldPassword: old_password.value,
      newPassword: new_password.value 
    }
    const response =  await axios.post('/api/auth/change-password', newPassword, {
      headers: {
        Authorization: `Bearer ${authStore.getToken}`
      }
    });
    
    toastStore.setMessage('Successfully changed password! Sign in again.');
    toastStore.toggleVisibility();
    
    authStore.removeToken();
    authStore.setRole(null);
    authStore.setUser(null);

    router.push('/login');
    
    }catch (error) {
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
};
</script>

<style scoped>
.label {
  @apply flex mb-1 text-sm font-medium justify-start  text-charcoal;
}
</style>