<template>
  <div class="flex flex-col lg:flex-row transition-all duration-500 space-y-6 lg:space-y-0 lg:space-x-6">
 
 
    <div
      :class="[
        'transition-all duration-500 space-y-4',
        selected ? 'lg:w-1/3' : 'w-full'
      ]"
    >
    <div class="flex justify-end space-x-3">
        <span class="text-charcoal font-medium">Show archived</span>
        <button
   @click="toggleArchived"
   id="toggle-archived"
   :class="[
     'relative inline-flex h-6 w-11 items-center rounded-full transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-charcoal focus:ring-offset-2',
     showArchived ? 'bg-charcoal' : 'bg-gray-300'
   ]"
 >
   <span
     :class="[
       'inline-block h-4 w-4 transform rounded-full bg-white transition-transform duration-200',
       showArchived ? 'translate-x-6' : 'translate-x-1'
     ]">
   </span>
 </button>
    </div>
      <div
        v-for="(search, index) in searches.searches"
        :key="index"
        :id="search.id"
        @click="selectSearch(search)"
        class="cursor-pointer rounded-xl p-4 sm:p-6 transition-all duration-300 shadow-md hover:scale-[1.02]"
        :class="selected?.location === search.location
          ? 'bg-charcoal text-pearl'
          : search.active ? 'bg-pearl text-charcoal' : 'bg-gray-300 text-charcoal'"
      >
      <div>
<h2 class="text-xl sm:text-2xl font-semibold mb-1">{{ search.location }}</h2>
        <p class="text-sm">{{ search.area }} m² · {{ search.numberOfRooms }} rooms</p>
        <div class="flex justify-center items-center font-semibold !mt-4">
          <p class="text-xl sm:text-2xl">{{  formatPrice(search.current_price) }}</p>
          <font-awesome-icon
            v-if="displayArrowUp(search.trend) && search.active"
            icon="angles-up"
            class="!text-2xl text-green-600 ml-2"
            title="Price increased" />
          <font-awesome-icon
            v-if="displayArrowDown(search.trend) && search.active"
            icon="angles-down"
            class="!text-2xl text-red-600 ml-2"
            title="Price decreased" />

          <font-awesome-icon
            v-if="displayConstant(search.trend) && search.active"
            icon="equals"
            class="!text-2xl ml-2" 
            title="Price did not change" />
        </div>
        <div :class="['!text-sm', search.prc > 0 ? '!text-green-600' : '!text-red-600']"
 v-if="!displayConstant(search.trend) && search.active">
          <p>{{ formatChange(search.prc) }}%</p>
      </div>
      </div>
        <div class="!text-lg flex justify-center space-x-4 mt-6">
            <font-awesome-icon v-if="!search.active" @click.stop="unarchive(search.id)" icon="box-open" class="mr-2 transition duration-200 hover:text-my-green" title="Unarchive"/>
            <font-awesome-icon v-if="search.active" @click.stop="archive(search.id)" icon="archive" class="mr-2 transition duration-200 hover:text-red-500" title="Archive"/>
            <font-awesome-icon v-if="search.active" @click.stop="update(search.id)" icon="refresh" class="mr-2 transition duration-200 hover:text-blue-500" title="Update the price"/>
        </div>
      </div>
      <div class="w-full flex justify-center mt-6">
      <RouterLink
        to="/search" 
        class="w-full bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300"
      >
        <font-awesome-icon icon="magnifying-glass" class="mr-2 " />
        New search
      </RouterLink>
    </div>
    </div>
    

    <transition name="fade-slide">
      <div v-if="selected" class="lg:w-2/3 space-y-6 animate-fade-in-up">
        <div class="flex flex-col md:flex-row space-y-4 md:space-y-0 md:space-x-6 min-h-80">
            <div class="relative flex-1 h-80 md:h-80 rounded-lg overflow-hidden shadow-md cursor-pointer" @click="expandMap">
              <div v-show="!isMapLoaded" class="flex items-center justify-center h-full bg-charcoal/20">
      <div class="animate-spin rounded-full h-16 w-16 border-t-4 border-charcoal border-opacity-70"></div>
    </div>

    <NewMap
      v-show="isMapLoaded"
      :initialLat="selected.latitude"
      :initialLon="selected.longitude"
      :address="selected.location"
      @loaded="onMapLoaded"
      :expand="false"
      class="w-full h-full"
    />
              
              <div class="absolute inset-0 z-50 flex items-center justify-center bg-black bg-opacity-60 text-white text-lg font-semibold hover:bg-opacity-70 transition-all duration-200">
                <div class="flex items-center space-x-2">
                  <font-awesome-icon icon="expand" class="text-xl" />
                  <span>Click to expand</span>
                </div>
              </div>
            </div>

            <div class="flex flex-col h-80 overflow-auto md:w-1/3 bg-pearl rounded-lg p-4 shadow-md">
              <h3 class="text-lg font-semibold mb-4 text-charcoal border-b border-charcoal/20 pb-2">Property Details</h3>
              <div class="flex flex-col space-y-3">
                <div class="flex items-center justify-between py-2 border-b border-charcoal/10">
                  <span class="text-charcoal/70 font-medium text-sm sm:text-base">Floor:</span>
                  <span class="text-charcoal font-semibold">{{ selected.floor }}</span>
                </div>
                <div class="flex items-center justify-between py-2 border-b border-charcoal/10">
                  <span class="text-charcoal/70 font-medium text-sm sm:text-base">Year:</span>
                  <span class="text-charcoal font-semibold">{{ selected.year }}</span>
                </div>
                <div class="flex items-center justify-between py-2 border-b border-charcoal/10">
                  <span class="text-charcoal/70 font-medium text-sm sm:text-base">Condition:</span>
                  <span class="text-charcoal font-semibold text-sm sm:text-base">{{ formatCondition(selected.condition) }}</span>
                </div>
                <div class="flex items-center justify-between py-2 border-b border-charcoal/10">
                  <span class="text-charcoal/70 font-medium text-sm sm:text-base">Market:</span>
                  <span class="text-charcoal font-semibold">{{ selected.marketType }}</span>
                </div>
                <div class="flex items-center justify-between py-2 ">
                  <span class="text-charcoal/70 font-medium text-sm sm:text-base">Building:</span>
                  <span class="text-charcoal font-semibold">{{ formatType(selected.buildingType) }}</span>
                </div>
              </div>
            </div>
        </div>
        

        <hr class="mx-auto w-full border-t border-charcoal/20" />

        <div>
            <h3 class="text-lg font-semibold mb-4 sm:mb-6 text-start text-charcoal">Additional Space</h3>
            <ul class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-2 gap-3 text-my-green text-sm">
                <li
                    v-for="([key], index) in additionalSpaceList"
                    :key="index"
                    class="flex items-center gap-2 bg-pearl rounded-lg px-3 py-2 shadow-sm hover:shadow-md transition-shadow"
                >
                    <span class="text-xl text-green-600">✔</span>
                    <span class="text-charcoal">{{ key }}</span>
                </li>
            </ul>
        </div>

        <div>
            <h3 class="text-lg font-semibold mb-4 sm:mb-6 text-start text-charcoal">Safety</h3>
            <ul class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-2 gap-3 text-my-green text-sm">
                <li
                    v-for="([key], index) in safetyList"
                    :key="index"
                    class="flex items-center gap-2 bg-pearl rounded-lg px-3 py-2 shadow-sm hover:shadow-md transition-shadow"
                >
                    <span class="text-xl text-green-600">✔</span>
                    <span class="text-charcoal">{{ key }}</span>
                </li>
            </ul>
        </div>

        <div>
            <h3 class="text-lg font-semibold mb-4 sm:mb-6 text-start text-charcoal">Equipment</h3>
            <ul class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-2 gap-3 text-my-green text-sm">
                <li
                    v-for="([key], index) in equipmentList"
                    :key="index"
                    class="flex items-center gap-2 bg-pearl rounded-lg px-3 py-2 shadow-sm hover:shadow-md transition-shadow"
                >
                    <span class="text-xl text-green-600">✔</span>
                    <span class="text-charcoal">{{ key }}</span>
                </li>
            </ul>
        </div>

        <div>
            <h3 class="text-lg font-semibold mb-4 sm:mb-6 text-start text-charcoal">Media</h3>
            <ul class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-2 gap-3 text-my-green text-sm">
                <li
                    v-for="([key], index) in mediaList"
                    :key="index"
                    class="flex items-center gap-2 bg-pearl rounded-lg px-3 py-2 shadow-sm hover:shadow-md transition-shadow"
                >
                    <span class="text-xl text-green-600">✔</span>
                    <span class="text-charcoal">{{ key }}</span>
                </li>
            </ul>
        </div>

        <PriceChart :history="selected.historyList" />
        
      </div>
    </transition>

    <Teleport to="body">
      <transition name="fade">
        <div
          v-if="mapExpanded && selected"
          class="fixed inset-0 z-[9999] bg-black bg-opacity-80 flex items-center justify-center p-4"
        >
        <button
          class="absolute top-0 right-0 z-50 px-4 py-4 text-pearl"
          @click="closeExpandedMap"
        >
          <font-awesome-icon icon="circle-xmark" class="text-2xl" /> 
        </button>
         
          
          <div class="relative flex w-full space-x-2 h-full max-h-[90vh] py-2 max-w-[90vw] rounded-xl shadow-lg">
            <NewMap 
              :initialLat="selected.latitude" 
              :initialLon="selected.longitude" 
              :address="selected.location"
              class="w-full h-full" 
            />
          </div>
        </div>
      </transition>
    </Teleport>
  </div>
  
  <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />
</template>

<script setup>
import { ref, computed, nextTick, onMounted, Teleport } from 'vue'
import MapComponent from '@/components/molecules/MapComponent.vue'
import PriceChart from '@/components/molecules/PriceChart.vue'
import ErrorModal from '@/components/molecules/ErrorModal.vue'
import { useAuthStore } from '@/stores/AuthStore'
import axios from 'axios'
import { useToastStore } from '@/stores/ToastStore';
import NewMap from '@/components/organisms/NewMap.vue'

const toastStore = useToastStore();

const showArchived = ref(false);
const mapExpanded = ref(false); 

const expandMap = () => {
  mapExpanded.value = true;
}

const closeExpandedMap = () => {
  mapExpanded.value = false;
}

const toggleArchived = () => {
  showArchived.value = !showArchived.value;
  const loadSearches = async () => {
    const payload = {
      "all": showArchived.value,
    }
    try {
      const response = await axios.post('/api/searches', payload, {
        headers: {
          'Authorization': `Bearer ${authStore.getToken}`
        }
      })
      searches.value = response.data;
    } catch (error) {
      isModalOpen.value = true;
      modalError.value = 'Failed to load searches. Please try again later.';
    }
  }
  
  loadSearches()
}

const displayArrowUp = (value) => {
  if (value === 0) return false;
  if (value > 0) return true;
  return false;
}

const displayArrowDown= (value) => {
  if (value === 0) return false;
  if (value > 0) return false;
  return true;
}

const displayConstant = (value) => {
  if (value === 0) return true;
  return false;
}

const formatPrice = (price) => {
  return new Intl.NumberFormat('pl-PL', {
    style: 'currency',
    currency: 'PLN',
    maximumFractionDigits: 0
  }).format(price)
}

const formatChange = (val) =>{
  return Number(val.toFixed(2));
}

const searches = ref({
  user: null,
  searches: []
})
const isModalOpen = ref(false);
const modalError = ref('');
const authStore = useAuthStore();
const isMapLoaded = ref(false)

const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
}

const archive = async (id) => {
    try {
      const response = await axios.put(`/api/searches/archive/${id}`, {}, {
        headers: {
          'Authorization': `Bearer ${authStore.getToken}`
        }
      })
      searches.value = response.data;

      const newSelected = selected.value
      ? searches.value.searches.find(s => s.id === selected.value.id)
      : null;

      if (newSelected) {
        selected.value = newSelected;
      } else {
        selected.value = null; 
      }

      showArchived.value = false;
      toastStore.setMessage('Search archived successfully!');
      toastStore.toggleVisibility();
    } catch (error) {
      isModalOpen.value = true;
      modalError.value = error.response.data.message;
    }
}

const unarchive = async (id) => {
    try {
      const response = await axios.put(`/api/searches/unarchive/${id}`, {}, {
        headers: {
          'Authorization': `Bearer ${authStore.getToken}`
        }
      })
      

      searches.value = response.data;

      const newSelected = selected.value
      ? searches.value.searches.find(s => s.id === selected.value.id)
      : null;

      if (newSelected) {
        selected.value = newSelected;
      } else {
        selected.value = null; 
      }

      showArchived.value = false;
      toastStore.setMessage('Search unarchived successfully!');
      toastStore.toggleVisibility();
    } catch (error) {
      isModalOpen.value = true;
      modalError.value = error.response.data.message;
    }
}

const expanded = ref(false);

const update = async (id) => {
    try {
      const response = await axios.get(`/api/searches/request/${id}`, {
        headers: {
          'Authorization': `Bearer ${authStore.getToken}`
        }
      })
      searches.value = response.data;

      const newSelected = selected.value
      ? searches.value.searches.find(s => s.id === selected.value.id)
      : null;

      if (newSelected) {
        selected.value = newSelected;
      } else {
        selected.value = null; 
      }
      
      showArchived.value = false;
      toastStore.setMessage('You have successfully requested new price estimation!');
      toastStore.toggleVisibility();
    } catch (error) {
      isModalOpen.value = true;
      modalError.value = error.response.data.message;
    }
}


onMounted(() => {
  const loadSearches = async () => {
    const payload = {
      "all": false,
    }
    try {
      const response = await axios.post('/api/searches', payload, {
        headers: {
          'Authorization': `Bearer ${authStore.getToken}`
        }
      })
      searches.value = response.data;
    } catch (error) {
      isModalOpen.value = true;
      modalError.value = 'Failed to load searches. Please try again later.';
    }
  }
  
  loadSearches()
})

const selected = ref(null)

const selectSearch = async (search) => {
  selected.value = search;
  isMapLoaded.value = false;
  await nextTick()
}

const equipmentList = computed(() => {
  if (!selected.value || !selected.value.equipment) return []
  return Object.entries(selected.value.equipment).filter(([_, val]) => val)
})

const mediaList = computed(() => {
  if (!selected.value || !selected.value.media) return []
  return Object.entries(selected.value.media).filter(([_, val]) => val)
})

const additionalSpaceList = computed(() => {
  if (!selected.value || !selected.value.additionalSpace) return []
  return Object.entries(selected.value.additionalSpace).filter(([_, val]) => val)
})

const safetyList = computed(() => {
  if (!selected.value || !selected.value.safety) return []
  return Object.entries(selected.value.safety).filter(([_, val]) => val)
})

const onMapLoaded = (val) => {
  isMapLoaded.value = val;
}


const formatCondition = (condition) => {
  if(condition === 'to_finish') return 'To finish'
  if(condition === 'open_structure') return 'Shell - open'
  if(condition === 'closed_structure') return 'Shell - closed'
  if(condition === 'ready_to_move_in') return 'Ready to move in'
}

const formatType = (type) => {
  if(type === 'block') return 'Block of flats'
  if(type === 'apartment') return 'Apartment building'
  if(type === 'loft') return 'Loft'
  if(type === 'tenement') return 'Tenement house'
}

</script>

<style scoped>
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in-up {
  animation: fadeInUp 0.4s ease-out both;
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.4s ease;
}
.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>