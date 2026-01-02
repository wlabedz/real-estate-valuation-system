<script setup>
defineProps({
  open: Boolean
});

const emit = defineEmits(['close']);
import axios from 'axios';

import { useRoute } from 'vue-router';
import { RouterLink } from 'vue-router';
import { computed, ref, onMounted, watch} from 'vue';
import { useAuthStore } from '@/stores/AuthStore';
import { useRouter } from 'vue-router';


  const router = useRouter();


const handleLogout = () => {
    router.push('/');
    authStore.removeToken();
    authStore.setRole(null);
    authStore.setUser(null);
};

const authStore = useAuthStore();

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

    console.log(userData);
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

const isRegisteredUser = computed(() => {
  return authStore.getRole === 'USER' || authStore.getRole === 'ADMIN';
});

const isAdminUser = computed(() =>{
  return authStore.getRole === 'ADMIN';
})

const isActiveLink = (routePath) => {
  const route = useRoute();
  return route.path === routePath;
};

</script>

<template>
  
  <transition name="slide">
    
    <aside
      v-if="open"
      class="fixed inset-y-0 right-0 z-50 w-64 bg-charcoal shadow-lg transition-transform duration-300"
    >
    <h2 class="text-pearl text-3xl flex justify-center mt-10 mb-5">Menu</h2>
    <h3  v-if="isRegisteredUser" class="px-6 text-pearl py-3 w-full text-left rounded-lg !text-md">You are logged in as:</h3>        
    <RouterLink
          @click="emit('close')"
          v-if="isRegisteredUser"
                to="/profile">
          <div class="flex justify-center items-center px-2 gap-4">
          <div  class="flex w-auto w-max-full justify-center gap-2 border-2 border-pearl hover:bg-driftwood hover:text-charcoal transition duration-300  mb-4 flex items-center space-x-2 bg-charcoal px-2 py-2 rounded-lg text-pearl ">
            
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
                class="w-8 h-8 !text-sm !text-charcoal"
              />
            </div>
            <span class="text-md !font-medium px-1 lg:px-2">{{ userName }}</span>
          </div>
          </div>
    </RouterLink>
    <hr class="my-4 mx-auto w-3/4 border-t border-pearl" />

      <div >
        <div class="flex flex-col px-2 space-y-2 w-full">
            <RouterLink
            @click="emit('close')"
                to="/"
                :class="[
          'px-4 py-3 w-full text-left rounded-lg !text-xl transition-all duration-300 ease-in-out',
          isActiveLink('/') 
            ? 'bg-driftwood text-charcoal text-xl scale-[1.02]' 
            : 'text-pearl hover:bg-driftwood hover:text-charcoal hover:text-xl hover:scale-[1.02]'
        ]"
                >
                <font-awesome-icon
                icon="house"
                :class="['mr-5']"
              />Homepage
            </RouterLink>
            <RouterLink
            @click="emit('close')"
                to="/search"
                :class="[
          'px-4 py-3 w-full text-left rounded-lg !text-xl transition-all duration-300 ease-in-out',
          isActiveLink('/search') 
            ? 'bg-driftwood text-charcoal text-xl scale-[1.02]' 
            : 'text-pearl hover:bg-driftwood hover:text-charcoal hover:text-xl hover:scale-[1.02]'
        ]"
                >
                <font-awesome-icon
                icon="magnifying-glass"
                :class="['mr-5']"/>Search
            </RouterLink>
            <RouterLink
            @click="emit('close')"
                v-if="isRegisteredUser"
                to="/profile"
                :class="[
          'px-4 py-3 w-full text-left rounded-lg !text-xl transition-all duration-300 ease-in-out',
          isActiveLink('/profile') 
            ? 'bg-driftwood text-charcoal text-xl scale-[1.02]' 
            : 'text-pearl hover:bg-driftwood hover:text-charcoal hover:text-xl hover:scale-[1.02]'
        ]"
                >
                <font-awesome-icon
                icon="user"
                :class="['mr-5']"/>
              Your profile
            </RouterLink>
            <RouterLink
            @click="emit('close')"
                v-if="isAdminUser"
                to="/admin"
                :class="[
          'px-4 py-3 w-full text-left rounded-lg !text-xl transition-all duration-300 ease-in-out',
          isActiveLink('/admin') 
            ? 'bg-driftwood text-charcoal text-xl scale-[1.02]' 
            : 'text-pearl hover:bg-driftwood hover:text-charcoal hover:text-xl hover:scale-[1.02]'
        ]"
                >
                <font-awesome-icon
                icon="user-gear"
                :class="['mr-5']"/>Admin dashboard
            </RouterLink>
            <RouterLink
            @click="emit('close')"
                v-if="isRegisteredUser"
                to="/searches"
                :class="[
          'px-4 py-3 w-full text-left rounded-lg !text-xl transition-all duration-300 ease-in-out',
          isActiveLink('/searches') 
            ? 'bg-driftwood text-charcoal text-xl scale-[1.02]' 
            : 'text-pearl hover:bg-driftwood hover:text-charcoal hover:text-xl hover:scale-[1.02]'
        ]"
                ><font-awesome-icon
                icon="clock-rotate-left"
                :class="['mr-5']"/>
              Your searches
            </RouterLink>
            <RouterLink
            @click="emit('close')"
                v-if="!isRegisteredUser"
                to="/login"
                :class="[
          'px-4 py-3 w-full text-left rounded-lg !text-xl transition-all duration-300 ease-in-out',
          isActiveLink('/login') 
            ? 'bg-driftwood text-charcoal text-xl scale-[1.02]' 
            : 'text-pearl hover:bg-driftwood hover:text-charcoal hover:text-xl hover:scale-[1.02]'
        ]"
        >
        <font-awesome-icon
                icon="right-to-bracket"
                :class="['mr-5']" />
              Sign in
            </RouterLink>
            <button
                @click="handleLogout(); emit('close')"
                v-if="isRegisteredUser"
                to="/logout"
                :class="[
          'px-4 py-3 w-full text-left rounded-lg !text-xl transition-all duration-300 ease-in-out',
          isActiveLink('/logout') 
            ? 'bg-driftwood text-charcoal text-xl scale-[1.02]' 
            : 'text-pearl hover:bg-red-500 hover:text-pearl hover:text-xl hover:scale-[1.02]'
        ]"
                >
                <font-awesome-icon
                icon="right-from-bracket"
                :class="['mr-5']"/>
                Sign out
          </button>
        </div>
      </div>
    </aside>
  </transition>
</template>

<style scoped>
.slide-enter-active,
.slide-leave-active {
  transition: transform 0.3s ease;
}
.slide-enter-from {
  transform: translateX(100%);
}
.slide-leave-to {
  transform: translateX(100%);
}
</style>
