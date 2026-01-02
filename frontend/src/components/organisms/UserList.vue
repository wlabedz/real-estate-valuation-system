<script setup>
import { ref, computed, onMounted } from 'vue';
import axios from 'axios';
import { useAuthStore } from '@/stores/AuthStore';
import { useToastStore } from '@/stores/ToastStore';
import ErrorModal from '@/components/molecules/ErrorModal.vue';

const authStore = useAuthStore();
const toastStore = useToastStore();

const users = ref([]);
const isLoading = ref(true);
const isModalOpen = ref(false);
const modalError = ref('');
const search = ref('');
const currentPage = ref(1);
const itemsPerPage = ref(10);
const sortField = ref('username');
const sortDirection = ref('asc');
const editingUser = ref(null);

const photoPreview = ref(null);

const showPhotoPreview = (user) => {
  photoPreview.value = user;
};

const closePhotoPreview = () => {
  photoPreview.value = null;
};

const removePhoto = async (username) => {
  try {
    await axios.delete(`/api/photo/${username}`, {
      headers: {
        Authorization: `Bearer ${authStore.getToken}`,
      },
    });
    toastStore.setMessage('Photo removed successfully');
    toastStore.toggleVisibility();
    photoPreview.value = null;
    fetchData();
  } catch (e) {
    console.error('Error removing photo:', e);
    photoPreview.value = null;  
    modalError.value = 'Could not remove photo';
    isModalOpen.value = true;
  }
};

const removeUser = async (user) => {
  var username_to_del = user.username;
  try {
    await axios.delete(`/api/users/${username_to_del}`, {
      headers: {
        Authorization: `Bearer ${authStore.getToken}`,
      },
    });
    toastStore.setMessage('User removed successfully');
    toastStore.toggleVisibility();
    fetchData();
  } catch (e) {
    modalError.value = 'Could not remove user';
    isModalOpen.value = true;
  }
};


const filteredUsers = computed(() => {
  const term = search.value.toLowerCase();
  let filtered = users.value.filter(user =>
    user.username.toLowerCase().includes(term) ||
    user.name.toLowerCase().includes(term) ||
    user.surname.toLowerCase().includes(term) ||
    user.mail.toLowerCase().includes(term)
  );

  filtered.sort((a, b) => {
    const aVal = a[sortField.value]?.toLowerCase() || '';
    const bVal = b[sortField.value]?.toLowerCase() || '';
    
    if (sortDirection.value === 'asc') {
      return aVal.localeCompare(bVal);
    }
    return bVal.localeCompare(aVal);
  });

  return filtered;
});

const paginatedUsers = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage.value;
  return filteredUsers.value.slice(start, start + itemsPerPage.value);
});

const totalPages = computed(() => Math.ceil(filteredUsers.value.length / itemsPerPage.value));

const pageNumbers = computed(() => {
  const pages = [];
  const total = totalPages.value;
  const current = currentPage.value;
  
  if (total <= 7) {
    for (let i = 1; i <= total; i++) pages.push(i);
  } else {
    if (current <= 4) {
      pages.push(1, 2, 3, 4, 5, '...', total);
    } else if (current >= total - 3) {
      pages.push(1, '...', total - 4, total - 3, total - 2, total - 1, total);
    } else {
      pages.push(1, '...', current - 1, current, current + 1, '...', total);
    }
  }
  return pages;
});

const fetchData = async () => {
  isLoading.value = true;
  try {
    const response = await axios.get('/api/users', {
      headers: {
        Authorization: `Bearer ${authStore.getToken}`,
      },
    });
    users.value = response.data;
  } catch (error) {
    modalError.value = 'Error fetching users';
    isModalOpen.value = true;
  } finally {
    isLoading.value = false;
  }
};

onMounted(fetchData);

const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
};

const startEditing = (user) => {
  editingUser.value = { ...user };
};

const cancelEdit = () => {
  editingUser.value = null;
};

const colors = {
  driftwood: '#d7cdb8'
};

const saveUser = async () => {
  if (!editingUser.value) return;
  
  try {
    await axios.patch('/api/admin/user', {
      username: editingUser.value.username,
      name: editingUser.value.name,
      surname: editingUser.value.surname,
      role: editingUser.value.role
    }, {
      headers: {
        Authorization: `Bearer ${authStore.getToken}`,
      },
    });

    toastStore.setMessage('User updated successfully');
    toastStore.toggleVisibility();
    editingUser.value = null;
    fetchData();
  } catch (e) {
    modalError.value = 'Could not update user';
    isModalOpen.value = true;
  }
};

// const changeRole = async (username, newRole) => {
//   try {
//     await axios.patch('/api/users/patch', {
//       username: username,
//       role: newRole
//     }, {
//       headers: {
//         Authorization: `Bearer ${authStore.getToken}`,
//       },
//     });

//     fetchData();
//   } catch (e) {
//     modalError.value = 'Could not change role';
//     isModalOpen.value = true;
//   }
// };

const sort = (field) => {
  if (sortField.value === field) {
    sortDirection.value = sortDirection.value === 'asc' ? 'desc' : 'asc';
  } else {
    sortField.value = field;
    sortDirection.value = 'asc';
  }
};

const goToPage = (page) => {
  if (page !== '...' && page >= 1 && page <= totalPages.value) {
    currentPage.value = page;
  }
};
</script>

<template>
  <ErrorModal v-if="isModalOpen" :error="modalError" @close="closeModal" />

  <div v-if="!isLoading" class="px-6">
    <div class="mx-auto">
      <div class="mb-4">
        <h1 class="text-3xl mb-2 !mt-4 text-charcoal">
          User Management
        </h1>
        <p class="text-gray-600">Manage user accounts, roles, and permissions</p>
      </div>

      <div class="p-6">
        <div class="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div class="relative flex-1 max-w-md">
            <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <svg class="h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
            <input
              v-model="search"
              type="text"
              placeholder="Search users..."
              class="block w-full pl-10 pr-3 py-2.5 border focus:ring-color-driftwood border-gray-300 rounded-lg focus:ring-2 focus:ring-opacity-50 focus:border-transparent transition-all duration-200"
            />
          </div>
          
          <div class="flex items-center gap-4">
            <div class="flex items-center gap-2">
              <label class="text-sm font-medium text-gray-700">Show:</label>
              <select 
                v-model="itemsPerPage" 
                class="border border-gray-300 rounded-lg px-3 focus:ring-color-driftwood py-2 text-sm focus:ring-2 focus:ring-opacity-50 focus:border-transparent"
              >
                <option value="5">5</option>
                <option value="10">10</option>
                <option value="25">25</option>
                <option value="50">50</option>
              </select>
            </div>
            
            <div class="text-sm text-green-800 bg-green-100 px-3 py-2 px-2 rounded-lg">
              <span class="font-semibold">{{ filteredUsers.length }}</span> users found
            </div>
          </div>
        </div>
      </div>

      <div  v-if="filteredUsers.length > 0" class="rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-pearl">
              <tr>
                <th 
                  v-for="field in ['username', 'name', 'mail', 'role']" 
                  :key="field"
                  @click="sort(field)"
                  class="px-6 py-4 text-charcoal bg-driftwood text-left text-xs font-semibold uppercase tracking-wider cursor-pointer transition-colors duration-200"
                >
                  <div class="flex items-center gap-2">
                    <span>{{ field === 'mail' ? 'Email' : field.charAt(0).toUpperCase() + field.slice(1) }}</span>
                    <div class="flex flex-col">
                      <svg 
                        class="h-3 w-3 transition-opacity duration-200"
                        :class="sortField === field && sortDirection === 'asc' ? 'opacity-100' : 'opacity-30'"
                        fill="currentColor" 
                        viewBox="0 0 20 20"
                      >
                        <path d="M14.707 12.707a1 1 0 01-1.414 0L10 9.414l-3.293 3.293a1 1 0 01-1.414-1.414l4-4a1 1 0 011.414 0l4 4a1 1 0 010 1.414z" />
                      </svg>
                      <svg 
                        class="h-3 w-3 transition-opacity duration-200 -mt-1"
                        :class="sortField === field && sortDirection === 'desc' ? 'opacity-100' : 'opacity-30'"
                        fill="currentColor" 
                        viewBox="0 0 20 20"
                      >
                        <path d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" />
                      </svg>
                    </div>
                  </div>
                </th>
                <th class="px-6 py-4 text-left text-xs bg-driftwood font-semibold uppercase tracking-wider text-charcoal">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-200">
              <tr 
                v-for="user in paginatedUsers" 
                :key="user.username"
                class="hover:bg-gray-50 transition-colors duration-200 cursor-pointer"
                @click="!editingUser || editingUser.username !== user.username ? startEditing(user) : null"
              >
                <td class="px-6 py-4 whitespace-nowrap">
                  <div class="flex items-center">
<Teleport to="body">
  <div v-if="photoPreview" class="fixed inset-0 bg-charcoal bg-opacity-60 backdrop-blur-sm flex items-center justify-center z-50" @click="closePhotoPreview">
    <div class="relative max-w-2xl max-h-[80vh] bg-white rounded-xl overflow-hidden shadow-2xl" @click.stop>
      <img :src="photoPreview.photo" :alt="photoPreview.username" class="w-full h-full object-cover" />
      <div class="absolute top-4 right-4 flex gap-2">
        <button
          @click="removePhoto(photoPreview.username)"
          class="w-10 h-10 flex items-center justify-center bg-red-500 hover:bg-red-600 text-white rounded-full shadow-lg transition-all duration-200"
          title="Remove photo"
        >
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path>
          </svg>
        </button>
        <button
          @click="closePhotoPreview"
          class="w-10 h-10 flex items-center justify-center bg-white bg-opacity-20 hover:bg-opacity-30 text-white rounded-full shadow-lg backdrop-blur-sm transition-all duration-200"
          title="Close"
        >
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
          </svg>
        </button>
      </div>
      <div class="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-charcoal via-charcoal/50 to-transparent p-6">
        <p class="text-white font-semibold text-lg">{{ photoPreview.name }} {{ photoPreview.surname }}</p>
        <p class="text-pearl text-sm opacity-90">@{{ photoPreview.username }}</p>
      </div>
    </div>
  </div>
</Teleport>

<div v-if="user.photo" class="h-10 w-10 rounded-full flex items-center bg-driftwood justify-center text-white font-semibold text-sm cursor-pointer hover:ring-2 hover:ring-driftwood hover:ring-offset-2 transition-all duration-200" @click="showPhotoPreview(user)">
  <img :src="user.photo" alt="User Photo" class="h-full w-full rounded-full object-cover" />
</div>
                    <div v-else class="h-10 w-10 rounded-full flex items-center bg-driftwood justify-center text-white font-semibold text-sm"
    >
                      {{ (user.name?.[0] || '') + (user.surname?.[0] || '') }}
                    </div>
                    <div class="ml-4">
                      <div class="text-sm font-medium text-gray-900">{{ user.username }}</div>
                    </div>
                  </div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <div v-if="editingUser && editingUser.username === user.username" class="flex gap-2">
                    <input
                      v-model="editingUser.name"
                      class="flex-1 px-3 py-1 border focus:ring-color-driftwood border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-opacity-50 focus:border-transparent"
                      placeholder="First name"
                    />
                    <input
                      v-model="editingUser.surname"
                      class="flex-1 px-3 py-1 border focus:ring-color-driftwood border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-opacity-50 focus:border-transparent"
                      placeholder="Last name"
                    />
                  </div>
                  <div v-else class="text-sm text-gray-900">
                    {{ user.name }} {{ user.surname }}
                  </div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <div class="text-sm text-gray-900">{{ user.mail }}</div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <div v-if="editingUser && editingUser.username === user.username">
                    <select 
                      v-model="editingUser.role" 
                      class="border border-gray-300 focus:ring-color-driftwood rounded-md px-3 py-1 text-sm focus:ring-2 focus:ring-opacity-50 focus:border-transparent"
                    >
                      <option value="USER">USER</option>
                      <option value="ADMIN">ADMIN</option>
                    </select>
                  </div>
                  <div v-else>
                    <span 
                      class="inline-flex px-3 py-1 text-xs font-semibold rounded-full"
                      :class="user.role === 'ADMIN' ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'"
                    >
                      {{ user.role }}
                    </span>
                  </div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm">
  <div v-if="editingUser && editingUser.username === user.username" class="flex gap-3 justify-center">
    <button
      @click.stop="saveUser"
      class="p-1.5 text-green-600 hover:text-green-700 hover:bg-green-100 rounded-full transition-all duration-200"
      title="Save changes"
    >
      <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
      </svg>
    </button>
    <button
      @click.stop="cancelEdit"
      class="p-1.5 text-red-500 hover:text-red-600 hover:bg-red-100 rounded-full transition-all duration-200"
      title="Cancel editing"
    >
      <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
      </svg>
    </button>
  </div>
  <div v-else class="flex gap-3 justify-center">
    <button
      @click.stop="startEditing(user)"
      class="p-1.5 text-driftwood hover:text-charcoal hover:bg-pearl rounded-full transition-all "
      title="Edit user"
    >
      <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"></path>
      </svg>
    </button>

    <button
      @click.stop="removeUser(user)"
      class="p-1.5 text-driftwood hover:text-charcoal hover:bg-pearl rounded-full transition-all "
      title="Remove user"
    >
      <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
      d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6M9 7h6m-7 0a1 1 0 011-1h4a1 1 0 011 1m-7 0h8" />
  </svg>
    </button>
  </div>
</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="bg-gray-50 px-6 py-4 border-t border-gray-200">
          <div class="flex items-center justify-between">
            <div class="text-sm text-gray-700">
              Showing 
              <span class="font-medium">{{ (currentPage - 1) * itemsPerPage + 1 }}</span>
              to 
              <span class="font-medium">{{ Math.min(currentPage * itemsPerPage, filteredUsers.length) }}</span>
              of 
              <span class="font-medium">{{ filteredUsers.length }}</span>
              results
            </div>
            
            <div class="flex items-center gap-1">
              <button
  @click="goToPage(currentPage - 1)"
  :disabled="currentPage === 1"
  class="px-3 py-2 text-sm font-medium text-gray-500 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors duration-200"
>
  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 19l-7-7 7-7m8 14l-7-7 7-7" />
</svg>
</button>
              
              <template v-for="page in pageNumbers" :key="page">
                <button
                  v-if="page !== '...'"
                  @click="goToPage(page)"
                  class="px-3 py-2 text-sm font-medium border border-gray-300 rounded-md transition-colors duration-200"
                  :class="page === currentPage 
                    ? 'text-white border-transparent' 
                    : 'text-gray-500 bg-white hover:bg-gray-50'"
                  :style="page === currentPage ? { backgroundColor: colors.driftwood } : {}"
                >
                  {{ page }}
                </button>
                <span v-else class="px-3 py-2 text-sm font-medium text-gray-500">...</span>
              </template>
              
              <button
                @click="goToPage(currentPage + 1)"
                :disabled="currentPage === totalPages"
                class="px-3 py-2 text-sm font-medium text-gray-500 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors duration-200"
              >
               <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 5l7 7-7 7M5 5l7 7-7 7" />
</svg>
              </button>
            </div>
          </div>
        </div>
        
      </div>
      <div v-else class="text-center text-gray-500 py-16 border border-dashed border-gray-300 rounded-xl transition-all duration-200">
  <p class="text-lg font-semibold">No users found</p>
  <p class="text-sm mt-2">Try adjusting your search.</p>
</div>
    </div>
  </div>
  <div v-if="isLoading" class=" text-charcoal flex items-center justify-center">
  <div class="flex space-x-2">
    <span class="w-3 h-3 bg-charcoal rounded-full animate-bounce [animation-delay:0s]"></span>
    <span class="w-3 h-3 bg-charcoal rounded-full animate-bounce [animation-delay:0.2s]"></span>
    <span class="w-3 h-3 bg-charcoal rounded-full animate-bounce [animation-delay:0.4s]"></span>
  </div>
</div>

</template>

<style scoped>

.overflow-x-auto::-webkit-scrollbar {
  height: 6px;
}

.overflow-x-auto::-webkit-scrollbar-track {
  background: #f0f0f0;
  border-radius: 3px;
}

.overflow-x-auto::-webkit-scrollbar-thumb {
  background: #d7cdb8;
  border-radius: 3px;
}

.overflow-x-auto::-webkit-scrollbar-thumb:hover {
  background: #d7cdb8;
}

* {
  transition-property: color, background-color, border-color, text-decoration-color, fill, stroke, opacity, box-shadow, transform, filter, backdrop-filter;
  transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
  transition-duration: 150ms;
}
</style>