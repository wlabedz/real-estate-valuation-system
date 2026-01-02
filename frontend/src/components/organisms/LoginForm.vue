<template>
  <div class="flex items-center justify-center ">
    <form class="p-6 rounded w-full max-w-md space-y-4">
      <div class="mb-2">
        <label for="username" class="block !flex !justify-start text-sm font-medium text-charcoal mb-1">Username</label>
        <input
          type="text"
          id="username"
          v-model="username"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': isError}"
          class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>
      <div v-if="isErrorUser" class="flex items-center">
        <img class="max-h-3 h-auto w-auto mr-2" :src="mark" alt="exclamation-mark" />
        <p class="text-red-500 text-xs">{{ messageErrorUser }}</p>
      </div>
      
      <div class="mt-2 mb-2">
        <label for="password" class="block !flex !justify-start text-sm font-medium text-charcoal mb-1">Password</label>
        <input
          type="password"
          id="password"
          v-model="password"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': isError}"
          class="border border-charcoal p-2 w-full rounded focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>
      <div v-if="isError" class="flex items-center">
        <img class="max-h-3 h-auto w-auto mr-2" :src="mark" alt="exclamation-mark" />
        <p class="text-red-500 text-xs">{{ messageError }}</p>
      </div>
      <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />
      <button type="submit" @click.prevent="handleSubmit" class="w-[400px] bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300">Sign in</button>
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
  username: string().required("Username is required"),
  password: string().required("Password is required"),
});


const authStore = useAuthStore();
const router = useRouter(); 
const isModalOpen = ref(false); 
const modalError = ref(''); 


const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
}


const username = ref('');
const password = ref('');
const isError = ref(false);
const messageError = ref('');
const messageErrorUser = ref('');

const isErrorUser = ref(false);
const errors = ref({});

const handleSubmit = async () => {
  
  try {
    const formData = {
    username: username.value,
    password: password.value
    };
    await schema.validate(formData, { abortEarly: false });
    const newLogin = {
      username: username.value,
      password: password.value 
    }
    const response =  await axios.post('/api/auth/login', newLogin);

    const token = response.data.accessToken;
    authStore.setToken(token);
    authStore.setUser(username.value);

    const decodedToken = jwtDecode.jwtDecode(token);
    const roles = decodedToken.roles || [];
    if(roles.includes('ADMIN')){
      authStore.setRole('ADMIN');
    }else{
      authStore.setRole('USER');
    };
    
    toastStore.setMessage('Successfully logged in!');
    toastStore.toggleVisibility();

    router.push('/profile');
    
    }catch (error) {
      if (error instanceof ValidationError) {
        
        if(username.value === '' || username.value === null){
          modalError.value = 'Username is required';
          isModalOpen.value = true;
          return;
        }
        if(password.value === '' || password.value === null){
          modalError.value = 'Password is required';
          isModalOpen.value = true;
          return;
        }
        
      }
      else if (axios.isAxiosError(error)) {
        if (error.response.status === 401) {
          modalError.value = 'Wrong username or password';
        }else if(error.response.status === 403) {
          modalError.value = 'Your account is not activated yet.';
        }else {
          modalError.value = `Error: ${error.message}`;
        }
      } else {
        modalError.value = `Error: ${error.message}`;
      }
      isModalOpen.value = true;
  }
};
</script>
<style scoped>
.label {
  @apply flex mb-1 text-sm font-medium justify-start  text-charcoal;
}
</style>