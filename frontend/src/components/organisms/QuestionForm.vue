<template>
  <div class="flex items-center justify-center ">
    <form class=" rounded w-full max-w-md space-y-4">
      <h2 class="text-2xl text-charcoal font-semibold text-center">Send us a message</h2>
      <div class="mb-2">
        <input
          type="text"
          id="mail"
          v-model="mail"
          class="border border-charcoal p-2 w-full rounded !focus-visible:outline-none !focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="Your email" required
        />
      </div>
      
      <div class="mt-2 mb-2">
        <textarea
          id="message"
          v-model="message"
          rows="8"
          class="border border-charcoal p-2 w-full rounded focus:outline-none focus:ring-0 focus:ring-charcoal placeholder-my-gray"
          placeholder="Your question" required
        ></textarea>
      </div>
      <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />
      <button type="submit" @click.prevent="handleSubmit" class="w-full bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300">Send message</button>
    </form>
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


const schema = object({
  mail: string().email("Invalid email format").required("Email is required"),
  message: string().required("Cannot submit empty message"),
});


const authStore = useAuthStore();
const router = useRouter(); 
const isModalOpen = ref(false); 
const modalError = ref(''); 


const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
}


const mail = ref('');
const message = ref('');

const handleSubmit = async () => {
  
  try {

    const fields = [
      { name: 'mail', value: mail.value },
      { name: 'message', value: message.value }
    ];

    for (const field of fields) {
      await schema.fields[field.name].validate(field.value);
    }

    const newQuestion = {
      mail: mail.value,
      message: message.value 
    }
    await axios.post('/api/questions', newQuestion);
    
    toastStore.setMessage('Successfully submitted your question');
    toastStore.toggleVisibility();

    message.value = '';
    mail.value = '';
  
  }catch (error) {
      modalError.value = `${error.message}`;
      isModalOpen.value = true;
  }
};
</script>
