<script setup>

import UserList from '../components/organisms/UserList.vue';
import QuestionList from '../components/organisms/QuestionList.vue';
import { useAuthStore } from '../stores/AuthStore';
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';
import { computed } from 'vue';

const authStore = useAuthStore();
const router = useRouter();

const userDetails = ref(null);

const userChosen = ref(true);
const questionChosen = ref(false);

onMounted(async () => {
    if(authStore.getRole !== 'ADMIN') {
        router.push('/unauthorized');
    }
    else{
        try {
            if(authStore.getToken){
                const response = await axios.get("/api/user", {
                    headers: {
                    'Authorization': `Bearer ${authStore.getToken}`,
                }
                });
            if (response.data) {
                userDetails.value = response.data;
            } else {
                router.push('/unauthorized');
            }}else{
                router.push('/unauthorized');
            }
        } catch (error) {
            console.error('Error fetching user details:', error);
        }
    }  
});

const openQuestionList = () => {
    userChosen.value = false;
    questionChosen.value = true;
};

const openUserList = () => {
    userChosen.value = true;
    questionChosen.value = false;
};

const currentComponent = computed(() => {
  return userChosen.value ? UserList : QuestionList;
});


</script>

<template>
  <div v-if="userDetails" class="flex justify-center items-center bg-pearl p-8 h-full items-center ">
    <div class="bg-smoke rounded-2xl animate-fade-in-up shadow-lg p-10 max-w-5xl w-full text-center space-y-6">
      
      <h1 class="text-charcoal w-full text-4xl">
        Welcome to Admin Dashboard, {{ userDetails.name }}!
      </h1>

      <p class="text-base text-gray-700 max-w-2xl !mt-2 mx-auto">
        Choose an action to manage users or questions.
      </p>

      <div class="flex justify-center items-center mt-6 space-x-2 ">
        <button @click="openUserList" :class="[
    'w-1/2 mb-4 py-2 text-base font-semibold rounded border-2 text-center transition duration-300',
    userChosen
      ? 'bg-charcoal text-smoke border-charcoal'
      : 'bg-smoke text-charcoal border-charcoal hover:bg-charcoal hover:text-smoke'
  ]">
        <font-awesome-icon icon="user" class="mr-2" />
        Manage Users
      </button>
      <button @click="openQuestionList" :class="[
    'w-1/2 mb-4 py-2 text-base font-semibold rounded border-2 text-center transition duration-300',
    questionChosen
      ? 'bg-charcoal text-smoke border-charcoal'
      : 'bg-smoke text-charcoal border-charcoal hover:bg-charcoal hover:text-smoke'
  ]">
        <font-awesome-icon icon="circle-question" class="mr-2" />
        Manage Questions
      </button>
      </div>

      <hr class="border-charcoal !my-4" />
      
      <transition name="fade-slide" mode="out-in">
  <div key="user" v-if="userChosen">
    <UserList class="w-full" />
  </div>
  <div key="question" v-else>
    <QuestionList class="w-full" />
  </div>
</transition>


    </div>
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
@keyframes bgMove {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

.bg-zen {
  background: linear-gradient(-45deg, #ece9e3, #f5f5f4, #d7cdb8, #ece9e3);
  background-size: 400% 400%;
  animation: bgMove 15s ease infinite;
}

.fade-slide-enter-active, .fade-slide-leave-active {
  transition: opacity 0.4s ease, transform 0.4s ease;
}
.fade-slide-enter-from {
  opacity: 0;
  transform: translateX(80px);
}
.fade-slide-enter-to {
  opacity: 1;
  transform: translateY(0);
}
.fade-slide-leave-from {
  opacity: 1;
  transform: translateY(0);
}
.fade-slide-leave-to {
  opacity: 0;
  transform: translateX(-80px);
}
</style>
  
