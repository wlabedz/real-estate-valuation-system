<template>
  <div class="flex items-center justify-center ">
    <form class="p-6 rounded w-full max-w-md space-y-4">
      <div class="mb-2">
        <label for="username" class="block !flex !justify-start text-sm font-medium text-charcoal mb-1">Username</label>
        <input
          type="text"
          id="username"
          v-model="username"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': errors.username || usernameFailed}"
          class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>
      <div class="mb-2 mt-2">
        <label for="name" class="block text-sm !flex !justify-start font-medium text-charcoal mb-1">Name</label>
        <input
          type="text"
          id="name"
          v-model="name"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': errors.name}"
          class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>

      <div class="mb-2 mt-2">
        <label for="surname" class="block text-sm !flex !justify-start font-medium text-charcoal mb-1">Surname</label>
        <input
          type="text"
          id="surname"
          v-model="surname"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': errors.surname}"
          class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>

        <div class="mb-2 mt-2">
        <label for="mail" class="block text-sm !flex !justify-start font-medium text-charcoal mb-1">Email address</label>
        <input
          type="text"
          id="mail"
          v-model="mail"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': errors.mail || mailFailed}"
          class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>

        <div class="mb-2 mt-2">
        <label for="password" class="block !flex !justify-start text-sm font-medium text-charcoal mb-1">Password</label>
        <input
          type="password"
          id="password"
          v-model="password"
          v-bind:class="{'border-red-500 p-2 w-full rounded focus:outline-none focus:ring-2 focus:ring-red-500 placeholder-my-gray': errors.password}"
          class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="" required
        />
      </div>

        <div class="mt-2 mb-2 flex flex-justify-center items-center">
          <input type="checkbox" v-model="consent" id="consent" name="consent" value="Consent">
          <label for="consent" class="block text-graphite text-md flex items-center mr-1 ml-2"> I have read and understood the </label>
          <RouterLink
            to="/rules" 
            class="block text-graphite text-md hover:text-driftwood underline"
          >rules</RouterLink>
        </div>
      
      <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />
      <button type="submit" @click.prevent="handleSubmit"  :disabled="loading" class="w-[400px] bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300">
        <span v-if="loading">Loading...</span>
        <span v-else>Sign up</span>
      </button>
    </form>
  </div>
</template>

  
  <script setup>
  import { ref, defineEmits, onMounted, computed} from 'vue';
  import axios from 'axios';
  import mark from '@/assets/images/exc_mark.png';
  import ErrorModal from '@/components/molecules/ErrorModal.vue';
  import * as yup from "yup";
  import { useAuthStore } from '@/stores/AuthStore';
  import * as jwtDecode from 'jwt-decode';
  import { useRouter } from 'vue-router';
  import { useToastStore } from '@/stores/ToastStore';

  const authStore = useAuthStore();
  const router = useRouter();
  const toastStore = useToastStore();
  const loading = ref(false);

  const schema = yup.object({
    username: yup.string()
      .required("Username is required")
      .min(5, "Username should not be shorter than 5 characters"),
    name: yup.string().required("Name is required"),
    surname: yup.string().required("Surname is required"),
    mail: yup.string().email("Email is invalid").required("Email is required"),
    password: yup
      .string()
      .min(8, "Password should contain at least 8 characters")
      .max(12, "Password should not exceed 12 characters")
      .matches(
        /^(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).+$/,
        "Password should contain at least one special sign and capital letter"
      )
      .required("Password is required"),
    consent: yup.bool().oneOf([true], "You must accept the rules"),
  });


const isModalOpen = ref(false); 
const modalError = ref(''); 

const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
}
  
const emit = defineEmits(['register']);

const username = ref('');
const name = ref('');
const surname = ref('');
const mail = ref('');
const password = ref('');
const errorPassword = ref(false);
const usernameFailed = ref(false);
const mailFailed = ref(false);
const consent = ref(false);

const errors = ref({});

  
const handleSubmit = async () => {
  loading.value = true; 
  try {
    const fields = [
      { name: 'username', value: username.value },
      { name: 'name', value: name.value },
      { name: 'surname', value: surname.value },
      { name: 'mail', value: mail.value },
      { name: 'password', value: password.value },
      { name: 'consent', value: consent.value }
    ];

    for (const field of fields) {
      await schema.fields[field.name].validate(field.value);
    }
      
    const newUser = {
      name: name.value,
      surname: surname.value,
      username: username.value,
      mail: mail.value,
      password: password.value,
    }

    await axios.post('/api/auth/register', newUser);
    
    loading.value = false;
    emit('register');
    toastStore.setMessage('Successfully signed up!');
    toastStore.toggleVisibility();
    router.push('/wait')
      
  } catch (error) {
    loading.value = false;
    if (error instanceof yup.ValidationError) {
      modalError.value = error.message;
      isModalOpen.value = true;
    }
    else if (axios.isAxiosError(error)) {
      if (error.response) {
        modalError.value = error.response.data || 'An error occurred';
      } else if (error.request) {
        modalError.value = 'Server does not respond.';
      } else {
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