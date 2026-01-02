<template>
  <nav class="fixed top-0 left-0 right-0 w-screen z-20 sticky bg-driftwood shadow-lg ">
    <div class="mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between h-auto py-6 items-center">
        <RouterLink to="/" class="flex items-center gap-2">
          <img :src="logo" alt="Logo" class="max-h-20 w-auto" />
        </RouterLink>

        
        <div class="flex items-center gap-4">
          <div
          @mouseenter="showPopover = true"
  @mouseleave="showPopover = false"
          v-if="isRegisteredUser"
                to="/profile">
          <div  class="border-2 border-charcoal flex items-center space-x-2 bg-driftwood hover:bg-charcoal px-2 py-2 rounded-full text-charcoal hover:text-pearl transition duration-300">
            
            <div class="w-10 h-10 rounded-full overflow-hidden bg-smoke flex items-center justify-center">
              <img
                v-if="userPhoto"
                :src="userPhoto"
                alt="User Avatar"
                class="w-full h-full object-cover"
              />
              <font-awesome-icon
                v-else
                icon="user-circle"
                class="w-8 h-8 text-xl !text-charcoal"
              />
            </div>
            <span class="lg:text-lg !font-medium px-1 lg:px-2">{{ userName }}</span>
          </div>
          <transition
    enter-active-class="transition transform ease-out duration-200"
    enter-from-class="opacity-0 scale-95"
    enter-to-class="opacity-100 scale-100"
    leave-active-class="transition transform ease-in duration-150"
    leave-from-class="opacity-100 scale-100"
    leave-to-class="opacity-0 scale-95"
  >
          <div
            v-if="showPopover"
            class="absolute right-10 mt-2 w-64 bg-charcoal text-pearl shadow-xl rounded-lg p-4 z-50"
          >
          <p class="font-semibold">{{ userName }}</p>
          <p class="text-sm text-ash">{{  us_userName }}</p>
    <p class="text-sm text-ash mb-4">{{ userEmail }}</p>

    <div class="flex flex-col space-y-2">
      <RouterLink
        to="/profile"
        class="px-2 py-2 !text-sm font-semibold rounded border-2 border-pearl hover:bg-pearl hover:text-charcoal bg-charcoal text-pearl text-center transition duration-300"
      >
        Your profile
      </RouterLink>
      <RouterLink
        to="/change-password"
        class="px-2 py-2 !text-sm font-semibold rounded border-2 border-pearl hover:bg-pearl hover:text-charcoal bg-charcoal text-pearl text-center transition duration-300"
      >
        Change Password
      </RouterLink>
      <button
        @click="handleLogout"
        class="px-2 py-2 !text-sm font-semibold rounded border-2 border-pearl hover:bg-red-500 hover:text-pearl bg-charcoal text-pearl text-center transition duration-300"
      >
        Sign Out
    </button>
    </div>
  </div>
          </transition>
        </div>
          <button @click="$emit('toggle-sidebar')" class="text-charcoal hover:scale-110 transition-transform duration-200">
            <svg class="w-8 h-8" fill="none" stroke="currentColor" stroke-width="2"
                 viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round"
                    d="M4 6h16M4 12h16M4 18h16"/>
            </svg>
          </button>

        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import logo from '@/assets/images/logo_nestimate.png';
import { RouterLink } from 'vue-router';
import { ref, computed, watch, onMounted } from 'vue';
import axios from 'axios';
import { useAuthStore } from '@/stores/AuthStore';
import { useRouter } from 'vue-router';


const router = useRouter();


const handleLogout = async () => {
  authStore.removeToken();
  authStore.setRole(null);
  authStore.setUser(null);
  await router.push('/');
};

const showPopover = ref(false);


const authStore = useAuthStore();

const isRegisteredUser = computed(() => {
  return authStore.getRole === 'USER' || authStore.getRole === 'ADMIN';
});

const userData = ref({
  name: null,
  surname: null,
  email: null,
  username: null,
  photo: null,

});

const fetchUserData = async () => {
  if (!authStore.getToken) return;

  try {
    const { data } = await axios.get('/api/user', {
      headers: {
        Authorization: `Bearer ${authStore.getToken}`
      }
    });
    userData.value.name = data.name;
    userData.value.surname = data.surname;
    userData.value.mail = data.mail;
    userData.value.username = data.username;
    userData.value.photo = data.photo;
  } catch (error) {
    console.error('Error fetching user data:', error);
  }
};

onMounted(fetchUserData);

watch(() => authStore.getToken, (newToken) => {
  if (newToken) fetchUserData();
});

watch(() => authStore.getSignal, () => {
  fetchUserData();
});

const userName = computed(() => userData.value.name + ' ' + userData.value.surname);
const userPhoto = computed(() => userData.value.photo);
const us_userName = computed(() => userData.value.username);
const userEmail = computed(() => userData.value.mail);
</script>
