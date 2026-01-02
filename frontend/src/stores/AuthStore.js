import { defineStore } from "pinia";
import { ref, computed } from "vue";

export const useAuthStore = defineStore("auth", () => {
  const user = ref(null);
  const role = ref(null);
  const userPhoto = ref(null);
  const userName = ref(null);

  const token = ref(null);

  const getRole = computed(() => role.value);
  const setRole = (newRole) => {
    role.value = newRole;
  }

  const refreshUserSignal = ref(false);
  const refreshUser = () => {
    refreshUserSignal.value = !refreshUserSignal.value;
  };
  const getToken = computed(() => token.value);

  const getUser = computed(() => user.value);

  const getUserPhoto = computed(() => userPhoto.value);
  const setUserPhoto = (newPhoto) => {
    userPhoto.value = newPhoto;
  };

  const getUserName = computed(() => userName.value);
  const setUserName = (newName) => {
    userName.value = newName;
  }

  const removeToken = () =>{
    token.value = null;
  };


  const setToken = (newToken) => {
    token.value = newToken;
  }

  const getSignal = computed(() => refreshUserSignal.value);

  
  const setUser = (newUser) => {
    user.value = newUser;
  };

  return {
    user,
    refreshUserSignal,
    refreshUser,
    getSignal,
    setUser,
    getUser,
    getRole,
    setRole,
    getToken,
    setToken,
    removeToken,
    userPhoto,
    getUserPhoto,
    setUserPhoto,
    setUserName,
    getUserName,
    userName,
  };
});