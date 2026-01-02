<script setup>
import { ref, computed, onMounted } from 'vue';
import axios from 'axios';
import { useAuthStore } from '@/stores/AuthStore';
import { useToastStore } from '@/stores/ToastStore';
import ErrorModal from '@/components/molecules/ErrorModal.vue';
import { ValidationError, string, object } from 'yup';

const authStore = useAuthStore();
const toastStore = useToastStore();

const questions = ref([]);
const isLoading = ref(true);
const isModalOpen = ref(false);
const modalError = ref('');
const search = ref('');
const currentPage = ref(1);
const itemsPerPage = ref(10);
const sortField = ref('createdAt');
const sortDirection = ref('desc');
const respondingQuestion = ref(null);
const responseText = ref('');
const showResponded = ref(false);

const colors = {
  driftwood: '#d7cdb8'
};

const schema = object({
  message: string().required("You cannot submit blank response")
});


const loading = ref(false);

const fetchData = async () => {
  isLoading.value = true;
  try {
    const response = await axios.post('/api/questions/get', 
      { answered: showResponded.value ? true : false }, 
      { headers: { Authorization: `Bearer ${authStore.getToken}` } }
    );
    questions.value = response.data;
  } catch (error) {
    modalError.value = 'Error fetching questions';
    isModalOpen.value = true;
  } finally {
    isLoading.value = false;
  }
};

const fetchDataNoLoading = async () => {
  try {
    const response = await axios.post('/api/questions/get', 
      { answered: showResponded.value ? true : false }, 
      { headers: { Authorization: `Bearer ${authStore.getToken}` } }
    );
    questions.value = response.data;
  } catch (error) {
    modalError.value = 'Error fetching questions';
    isModalOpen.value = true;
  } finally {
    isLoading.value = false;
  }
};

const filteredQuestions = computed(() => {
  const term = search.value.toLowerCase();
  let filtered = questions.value.filter(q =>
    q.question.toLowerCase().includes(term) ||
    q.mail.toLowerCase().includes(term)
  );

  filtered.sort((a, b) => {
    let aVal = a[sortField.value];
    let bVal = b[sortField.value];
    if (typeof aVal === 'string') {
      return sortDirection.value === 'asc'
        ? aVal.localeCompare(bVal)
        : bVal.localeCompare(aVal);
    }
    if (aVal && typeof aVal === 'object' && aVal.toISOString) {
      aVal = new Date(aVal).getTime();
      bVal = new Date(bVal).getTime();
    }
    return sortDirection.value === 'asc' ? aVal - bVal : bVal - aVal;
  });

  return filtered;
});

const paginatedQuestions = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage.value;
  return filteredQuestions.value.slice(start, start + itemsPerPage.value);
});

const totalPages = computed(() => Math.ceil(filteredQuestions.value.length / itemsPerPage.value));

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


const formatDate = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleDateString('pl-PL', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

const startResponding = (q) => {
  respondingQuestion.value = q;
  responseText.value = q.response || '';
};
const cancelResponding = () => {
  respondingQuestion.value = null;
  responseText.value = '';
};
const sendResponse = async () => {
  loading.value = true;
  try {
    const fields = [
      { name: 'message', value: responseText.value.trim() }
    ];
    for (const field of fields) {
      await schema.fields[field.name].validate(field.value);
    }
    const newResponse = {
      question: respondingQuestion.value.id,
      message: responseText.value.trim() 
    }
    await axios.post('/api/response', 
      newResponse,
      { headers: { Authorization: `Bearer ${authStore.getToken}` } }
    );
    loading.value = false;
    toastStore.setMessage('Response sent successfully');
    toastStore.toggleVisibility();
    respondingQuestion.value = null;
    responseText.value = '';
    fetchDataNoLoading();
  } catch (e) {
    loading.value = false;
    if (e instanceof ValidationError) {
        modalError.value = e.message;
        isModalOpen.value = true;
      }
      else{
        modalError.value = 'Could not send response';
        isModalOpen.value = true;
      }
  }
};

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

const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
};

onMounted(fetchData);
</script>

<template>
  <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />

  <div v-if="!isLoading" class="px-6 bg-smoke">
    <div class="mx-auto">

    <div class="mb-4">
      <h1 class="text-3xl mb-2 mt-4 text-charcoal">
        Questions Management
      </h1>
      <p class="text-gray-600">View and respond to user questions</p>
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
            placeholder="Search questions..."
            class="block w-full pl-10 pr-3 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-charcoal focus:ring-opacity-50 focus:border-transparent transition-all duration-200"
          />
        </div>
        
        <div class="flex items-center gap-4">
  
          <div class="flex items-center gap-3">
            <span class="text-sm font-medium text-gray-700">Show responded</span>
            <button
              @click="showResponded = !showResponded; fetchDataNoLoading()"
              :class="[
                'relative inline-flex h-6 w-11 items-center rounded-full transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-charcoal focus:ring-offset-2',
                showResponded ? 'bg-charcoal' : 'bg-gray-300'
              ]"
            >
              <span
                :class="[
                  'inline-block h-4 w-4 transform rounded-full bg-white transition-transform duration-200',
                  showResponded ? 'translate-x-6' : 'translate-x-1'
                ]">
              </span>
            </button>
          </div>
          
          <div class="text-sm text-green-800 bg-green-100 px-3 py-2 rounded-lg font-medium">
            <span class="font-semibold">{{ filteredQuestions.length }}</span> questions found
          </div>
        </div>
      </div>
    </div>

    <div v-if="filteredQuestions.length > 0">
      <div class="rounded-xl shadow-lg overflow-hidden bg-pearl">
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 p-6">
          <div 
            v-for="q in paginatedQuestions" 
            :key="q.id" 
            class="rounded-lg p-4 transition-all duration-200 hover:bg-pearl bg-smoke shadow-sm hover:shadow-md border border-charcoal"
          >
            <div class="flex items-start justify-between mb-3">
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 bg-charcoal rounded-full flex items-center justify-center text-white font-semibold text-sm">
                  {{ q.mail.charAt(0).toUpperCase() }}
                </div>
                <div class="flex flex-col text-left">
                  <p class="text-xs text-gray-500">{{ formatDate(q.createdAt) }}</p>
                  <p class="text-sm truncate max-w-[200px] font-medium text-charcoal">{{ q.mail }}</p>
                </div>
              </div>
              
              <span 
                :class="q.status === 'Responded' 
                  ? 'text-green-800' 
                  : 'text-red-800'"
                class="inline-flex px-3 py-1 text-xs font-semibold rounded-full"
                :style="q.status === 'Responded' 
                  ? { backgroundColor: '#dcfce7' }
                  : { backgroundColor: '#fef2f2' }"
              >
                {{ q.status }}
              </span>
            </div>

            <hr class="border-gray-200 mb-4" />

            <div class="mb-4">
              <p class="text-sm text-left text-charcoal leading-relaxed !break-words !whitespace-normal">
                {{ q.question }}
              </p>
            </div>

            <div class="">
              <div v-if="respondingQuestion?.id === q.id" class="space-y-3">
                <textarea 
                  v-model="responseText" 
                  class="w-full rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-charcoal focus:ring-opacity-50 resize-none transition-all duration-200 bg-white shadow-sm border border-gray-300"
                  rows="3"
                  placeholder="Type your response here..."
                ></textarea>
                <div class="flex flex-col lg:flex-row gap-2">
                  <button 
                    @click="sendResponse" 
                    :disabled="loading"
                    class="w-full lg:w-1/2 flex justify-center px-2 py-2 text-sm font-semibold rounded-lg border-2 hover:bg-charcoal hover:text-white bg-pearl text-charcoal border-charcoal transition-all duration-300 ease-in-out flex items-center gap-2"
                  
                  >
                  <span v-if="loading">Loading...</span>
    <span v-else>Send</span>
                  </button>
                  <button 
                    @click="cancelResponding" 
                    class="w-full lg:w-1/2 flex justify-center px-2 py-2 text-sm font-semibold rounded-lg border-2 hover:bg-red-500 hover:text-white bg-pearl text-charcoal border-charcoal transition-all duration-300 ease-in-out flex items-center gap-2"
                    
                  >
                    Cancel
                  </button>
                </div>
              </div>
              
              <div v-else>
                <div v-if="q.response" class="space-y-2">
                  <hr class="border-gray-200 mb-4" />
                  
                  <p class="text-xs text-left font-medium text-charcoal">{{  formatDate(q.respondedAt) }} by {{ q.respondent_username }}:</p>
                  <p class="text-sm text-left text-charcoal rounded-lg ">{{ q.response }}</p>
                </div>
                <button
  v-else
  @click="startResponding(q)"
  class="w-full flex justify-center px-2 py-2 text-sm font-semibold rounded-lg border-2 hover:bg-charcoal hover:text-white bg-pearl text-charcoal border-charcoal transition-all duration-300 ease-in-out flex items-center gap-2"

>Respond
</button>
              </div>
            </div>
          </div>
        </div>

        <div class="bg-gray-50 px-6 py-4 border-t border-gray-200">
          <div class="flex items-center justify-between">
            <div class="text-sm text-gray-700">
              Showing <span class="font-medium">{{ (currentPage - 1) * itemsPerPage + 1 }}</span>
              to <span class="font-medium">{{ Math.min(currentPage * itemsPerPage, filteredQuestions.length) }}</span>
              of <span class="font-medium">{{ filteredQuestions.length }}</span> results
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
    </div>

    <div v-else class="text-center text-gray-500 py-16 border border-dashed border-gray-300 rounded-xl">
      <p class="text-lg font-semibold">No questions found</p>
      <p class="text-sm mt-2">Try adjusting your search or filters.</p>
    </div>
    
    </div>
  </div>

  <div v-if="isLoading" class="flex items-center justify-center py-10">
    <div class="flex space-x-2">
      <span class="w-3 h-3 bg-charcoal rounded-full animate-bounce [animation-delay:0s]"></span>
      <span class="w-3 h-3 bg-charcoal rounded-full animate-bounce [animation-delay:0.2s]"></span>
      <span class="w-3 h-3 bg-charcoal rounded-full animate-bounce [animation-delay:0.4s]"></span>
    </div>
  </div>
</template>

<style scoped>
@keyframes bounce {
  0%, 20%, 53%, 80%, 100% {
    transform: translate3d(0,0,0);
  }
  40%, 43% {
    transform: translate3d(0,-30px,0);
  }
  70% {
    transform: translate3d(0,-15px,0);
  }
  90% {
    transform: translate3d(0,-4px,0);
  }
}

* {
  transition-property: color, background-color, border-color, text-decoration-color, fill, stroke, opacity, box-shadow, transform, filter, backdrop-filter;
  transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
  transition-duration: 150ms;
}
</style>