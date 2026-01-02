<script setup>
import { ref, defineProps, onMounted, computed } from 'vue';
import axios from 'axios';
import ErrorModal from '../molecules/ErrorModal.vue';
import { useAuthStore } from '../../stores/AuthStore';
import { useToast } from 'vue-toastification';
import { object, string , ValidationError} from 'yup';
import { useToastStore } from '@/stores/ToastStore';
import { useRouter } from 'vue-router';

const toastStore = useToastStore();
const router = useRouter();
const toast = useToast();
const authStore = useAuthStore();
const editMode = ref(false);
const userDetailsFull = ref(null);

const isModalOpen = ref(false);
const modalError = ref('');

const schema = object({
  name: string().required("Name is required"),
  surname: string().required("Surname is required")
});

const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
};

const props = defineProps({
  userDetail: Object,
});

const handleSubmitPhoto = () => {
  document.getElementById("photoInput").click();
};

const handleLogout = () => {
  router.push('/');
  authStore.removeToken();
  authStore.setRole(null);
  authStore.setUser(null);
};

const handleChangePassword = () => {
  router.push('/change-password');
};

const res = ref();

onMounted(async() => {
  userDetailsFull.value = props.userDetail;
  name.value = props.userDetail.name;
  surname.value = props.userDetail.surname;
});

const fetchData = async () => {
  try {
    if(authStore.getToken){
    const response = await axios.get("/api/user", {
        headers: {
          'Authorization': `Bearer ${authStore.getToken}`,
        }
    });
    if (response.data) {
      userDetailsFull.value = response.data;
    } else {
      console.error('No user found');
    }}
  } catch (error) {
    console.error('Error fetching user details:', error);
  }
};

const uploadPhoto = async (event) => {
  const file = event.target.files[0];
  if (file) {
    const formData = new FormData();
    formData.append('photo', file);

    try {
      const response = await axios.post('/api/userphotos', formData, {
        headers: {
          'Authorization': `Bearer ${authStore.getToken}`,
          'Content-Type': 'multipart/form-data'
        }});      
      if (response.status === 201) {
        toastStore.setMessage('Successfully uploaded photo!');
        toastStore.toggleVisibility();
        await fetchData();
        authStore.refreshUser();
        event.target.value = null;
      } else {
        console.error("Failed to upload photo");
      }
    } catch (error) {
      modalError.value = `Error: ${error.message}`;
      isModalOpen.value = true;
      console.error("Error uploading photo:", modalError.value);
    }
  }
};

const deletePhoto = async () => {
  try {
    const response = await axios.delete('/api/userphotos', {
      headers: {
        Authorization: `Bearer ${authStore.getToken}`,
      },
    });
    if (response.status === 200) {
      userDetailsFull.value.photo = null;
      toastStore.setMessage('Successfully deleted photo!');
      toastStore.toggleVisibility();
      await fetchData();
      authStore.refreshUser();
    } else {
      console.error("Failed to delete photo");
    }
  } catch (error) {
    modalError.value = `Error: ${error.message}`;
    isModalOpen.value = true;
    console.error("Error deleting photo:", modalError.value);
  }
};

const name = ref();
const surname = ref();

const handleChangeDetails = async() => {
  editMode.value = true;
}

const handleSubmit = async () => {
    try {

    const fields = [
      { name: 'name', value: name.value },
      { name: 'surname', value: surname.value }
    ];

    for (const field of fields) {
      await schema.fields[field.name].validate(field.value);
    }
    
    const updUser = {
      name : name.value,
      surname : surname.value,
    }
    
    await axios.patch(`./api/user`, updUser, {
      headers: {
        'Authorization': `Bearer ${authStore.getToken}`,
      }
    });
    
    editMode.value = false;
    fetchData();
    authStore.refreshUser();
    toastStore.setMessage('Successfully updated user details!');
    toastStore.toggleVisibility();
    } catch (error) {
    if (error instanceof ValidationError) {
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

<template>
  <div v-if="editMode" class="w-full">
    <div v-if="userDetailsFull" class="space-y-4">
      <div class="text-center mb-4">
        <h2 class="text-xl font-semibold text-charcoal">Edit Your Details</h2>
      </div>
      
      <form @submit.prevent="handleSubmit" class="space-y-3">
        <div class="space-y-3">
          <div>
            <label for="username" class="block text-sm font-medium text-charcoal mb-1">Username</label>
            <input
              type="text"
              id="username"
              :value="userDetailsFull.username"
              disabled
              class="w-full border border-gray-300 p-2 rounded bg-gray-100 text-gray-500 cursor-not-allowed text-sm"
            />
          </div>
          
          <div>
            <label for="name" class="block text-sm font-medium text-charcoal mb-1">Name</label>
            <input
              type="text"
              id="name"
              v-model="name"
              class="w-full border border-charcoal p-2 rounded focus:outline-none focus:ring-2 focus:ring-charcoal focus:border-transparent text-charcoal text-sm"
              placeholder="Enter your name"
            />
          </div>
          
          <div>
            <label for="surname" class="block text-sm font-medium text-charcoal mb-1">Surname</label>
            <input
              type="text"
              id="surname"
              v-model="surname"
              class="w-full border border-charcoal p-2 rounded focus:outline-none focus:ring-2 focus:ring-charcoal focus:border-transparent text-charcoal text-sm"
              placeholder="Enter your surname"
            />
          </div>
          
          <div>
            <label for="email" class="block text-sm font-medium text-charcoal mb-1">Email</label>
            <input
              type="email"
              id="email"
              :value="userDetailsFull.mail"
              disabled
              class="w-full border border-gray-300 p-2 rounded bg-gray-100 text-gray-500 cursor-not-allowed text-sm"
            />
          </div>
        </div>
        
        <div class="flex space-x-2 pt-3">
          <button 
            type="submit" 
            class="flex-1 bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300"
          >
            Save Changes
          </button>
          <button 
            @click="editMode = false"
            type="button" 
            class="flex-1 bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300"
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  </div>
  
  <div v-else class="w-full">
    <div v-if="userDetailsFull" class="space-y-4">
      
<div class="flex flex-col items-center space-y-3">
  <div class="relative">
    <div v-if="userDetailsFull.photo" class="relative">
      <img
        :src="userDetailsFull.photo"
        alt="Profile Image"
        class="w-36 h-36 rounded-full object-cover border-2 border-gray-200"
      />

      <div
        @click="handleSubmitPhoto"
        class="absolute -bottom-1 -right-1 bg-pearl rounded-full border border-charcoal p-1 cursor-pointer hover:bg-charcoal hover:text-pearl transition duration-200"
        title="Change photo"
      >
        <font-awesome-icon icon="pen" class="text-lg" />
      </div>

      <div
        @click="deletePhoto"
        class="absolute -bottom-1 -left-1 bg-pearl rounded-full border border-charcoal p-1 cursor-pointer hover:bg-charcoal hover:text-pearl transition duration-200"
        title="Delete photo"
      >
        <font-awesome-icon icon="trash" class="text-lg" />
      </div>
    </div>

    <div v-else class="relative">
      <div class="w-36 h-36 my-4 rounded-full bg-charcoal flex items-center justify-center">
        <font-awesome-icon icon="user" class="w-24 h-24 text-pearl" />

        <label
          for="photoInput"
          class="absolute -bottom-1 -right-1 bg-pearl rounded-full border border-charcoal p-1 cursor-pointer hover:bg-charcoal hover:text-pearl transition duration-200"
          title="Upload photo"
        >
          <font-awesome-icon icon="plus" class="text-lg" />
        </label>
      </div>
    </div>
  </div>

  <input
    id="photoInput"
    type="file"
    class="hidden"
    @change="uploadPhoto"
    accept="image/*"
  />
</div>

      <div class="space-y-3">
        <div class="flex justify-between items-center py-2 border-b border-gray-200">
          <span class="text-base font-medium text-charcoal">Username:</span>
          <span class="text-base text-charcoal">{{ userDetailsFull.username }}</span>
        </div>
        <div class="flex justify-between items-center py-2 border-b border-gray-200">
          <span class="text-base font-medium text-charcoal">Name:</span>
          <span class="text-base text-charcoal">{{ userDetailsFull.name }}</span>
        </div>
        <div class="flex justify-between items-center py-2 border-b border-gray-200">
          <span class="text-base font-medium text-charcoal">Surname:</span>
          <span class="text-base text-charcoal">{{ userDetailsFull.surname }}</span>
        </div>
        <div class="flex justify-between items-center py-2">
          <span class="text-base font-medium text-charcoal">Email:</span>
          <span class="text-base text-charcoal">{{ userDetailsFull.mail }}</span>
        </div>
      </div>
      
      <div class="flex flex-col md:flex-row md:space-x-3 space-y-2 md:space-y-0 pt-2 w-full">
  <button 
    @click="handleChangeDetails" 
    class="w-full md:w-1/3 bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke text-charcoal text-center transition duration-300"
  >
    Edit Details
  </button>
  
  <button 
    @click="handleChangePassword"
    class="w-full md:w-1/3 bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke text-charcoal text-center transition duration-300"
  >
    Change Password
  </button>
  
  <button 
    @click="handleLogout"
    class="w-full md:w-1/3 bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-red-500 hover:text-smoke text-charcoal text-center transition duration-300"
  >
    <font-awesome-icon icon="right-to-bracket" class="mr-2" />
    Sign Out
  </button>
</div>

      
      <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />
    </div>
  </div>
</template>