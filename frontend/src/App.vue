<script setup>
import { ref } from 'vue';
import MainNavbar from '@/components/organisms/MainNavbar.vue';
import Sidebar from '@/components/organisms/Sidebar.vue';
import Footer from '@/components/organisms/Footer.vue';
import { RouterView } from 'vue-router';

import { useToastStore } from '@/stores/ToastStore';
import SuccessToast from '@/components/molecules/SuccessToast.vue';
const toastStore = useToastStore();

const sidebarOpen = ref(false);
const toggleSidebar = () => {
  sidebarOpen.value = !sidebarOpen.value;
};
const closeSidebar = () => {
  sidebarOpen.value = false;
};
</script>


<template>
  <div class="flex h-screen">
    <SuccessToast :isVisible="toastStore.getVisibility" :message="toastStore.getMessage" />

    <Sidebar :open="sidebarOpen" @close="closeSidebar" />

    <transition name="fade">
      <div
        v-if="sidebarOpen"
        class="fixed inset-0 z-40 bg-black bg-opacity-60"
        @click="closeSidebar"
      ></div>
    </transition>
    

    <div class="flex-1 flex flex-col min-h-screen">

      <MainNavbar @toggle-sidebar="toggleSidebar" />

      <main class="flex-1">
        <keep-alive>
          <RouterView />
        </keep-alive>
      </main>

      <Footer></Footer>
    </div>
  </div>
</template>

<style scoped>
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}
</style>
