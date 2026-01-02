<script setup>
import { ref, reactive, computed, onMounted, watch, nextTick, onUnmounted } from 'vue';
import { Settings, MapPin, Eye, EyeOff } from 'lucide-vue-next';
import { defineProps } from 'vue';
import { defineEmits
 } from 'vue';
import { map } from 'leaflet';


 const emit = defineEmits(['loaded'])
 

const props = defineProps({
  initialLat: {
    type: Number,
    default: 50.0647
  },
  initialLon: {
    type: Number,
    default: 19.9450
  },
  address: {
    type: String,
    default: 'Kraków, Poland'
  },
  expand: {
    type: Boolean,
    default: true
  }
});


const showSidebar = ref(true);
const loading = ref(false);
const userLat = ref(props.initialLat || 50.0647);
const userLon = ref(props.initialLon || 19.9450);
const address = ref(props.address || 'Kraków, Poland');
const searchRadius = ref(1000);
const mapHtml = ref('');
const stats = ref({});
const mapKey = ref(0); 


onMounted(()=>{
  if(props.expand != null){
    showSidebar.value = props.expand;
  }
});


const categories = reactive([
  { name: 'church', label: 'Churches', colorClass: 'bg-blue-400', visible: true },
  { name: 'school', label: 'Schools', colorClass: 'bg-green-400', visible: true },
  { name: 'kindergarten', label: 'Kindergartens', colorClass: 'bg-red-400', visible: true },
  { name: 'pickup', label: 'Pickup points', colorClass: 'bg-cyan-400', visible: true },
  { name: 'shop', label: 'Shops', colorClass: 'bg-yellow-400', visible: true },
  { name: 'railway_station', label: 'Railway stations', colorClass: 'bg-purple-400', visible: true },
  { name: 'stop', label: 'Stops', colorClass: 'bg-gray-400', visible: true },
  { name: 'first_aid', label: 'First aid points', colorClass: 'bg-red-500', visible: true },
  { name: 'playground', label: 'Playgrounds', colorClass: 'bg-pink-400', visible: true },
  { name: 'green_area', label: 'Green areas', colorClass: 'bg-green-700', visible: true },
  { name: 'university', label: 'Universities', colorClass: 'bg-blue-800', visible: true }
]);


watch(() => props.initialLat, (val) => {
  if (val !== null && val !== undefined) {
    userLat.value = val;
  }
});

watch(() => props.initialLon, (val) => {
  if (val !== null && val !== undefined) {
    userLon.value = val;
  }
});

watch(() => props.address, (val) => {
  if (val) {
    address.value = val;
  }
});


watch([userLat, userLon], async ([newLat, newLon]) => {
  if (newLat && newLon) {
    await nextTick();
    generateMap();
  }
});


const getCategoryByName = (name) => {
  return categories.find(cat => cat.name === name);
};

const getVisibleCount = (categoryName) => {
  return stats.value[categoryName]?.length || 0;
};

const totalPOIs = computed(() => {
  return Object.values(stats.value).flat().length;
});


const toggleCategory = (categoryName) => {
  const category = categories.find(cat => cat.name === categoryName);
  if (category) {
    category.visible = !category.visible;
    if (mapHtml.value) {
      generateMap();
    }
  }
};

const highlightPlace = (place) => {
  console.log('Highlighting place:', place);
};

const generateMap = async () => {
  emit('loaded', false)
  if (loading.value) return;
  
  loading.value = true;
  mapHtml.value = null;
  
  try {
    const visiblePOITypes = categories
      .filter(cat => cat.visible)
      .map(cat => cat.name);

    const response = await fetch('http://127.0.0.1:5000/generate_map', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        lat: parseFloat(userLat.value),
        lon: parseFloat(userLon.value),
        adr: address.value,
        radius: searchRadius.value,
        poi_types: visiblePOITypes
      })
    });

    const data = await response.json();
    
    if (data.success) {
      mapHtml.value = '';
      await nextTick();
      
      mapHtml.value = data.html;
      stats.value = data.stats;
      
      mapKey.value++;
      emit('loaded', true)
    } else {
      console.error('Server error:', data);
      alert(`Error: ${data.error}`);
    }
  } catch (error) {
    console.error('Error generating map:', error);
    alert('Failed to generate map. Please try again.');
  } finally {
    loading.value = false;
  }
};

onUnmounted(() => {
  mapHtml.value = '';
  stats.value = {};
});

onMounted(() => {
  generateMap();
});
</script>

<template>
  <div class="w-full h-[500px] bg-charcoal rounded-lg shadow-2xl overflow-hidden border border-pearl/20">
    <div class="flex h-full relative">
      
      <div class="relative w-full">
        <div v-if="mapHtml" class="h-full">
          <button
            @click="showSidebar = !showSidebar"
            class="absolute top-4 right-4 z-50 bg-pearl/90 text-charcoal p-2 rounded-full shadow-lg hover:bg-pearl transition-colors flex items-center justify-center"
          >
            <Eye v-if="!showSidebar" class="w-5 h-5" />
            <EyeOff v-else class="w-5 h-5" />
          </button>
          <iframe
            :key="mapKey"
            :srcdoc="mapHtml"
            class="w-full h-full"
            frameborder="0"
          ></iframe>
        </div>
        
        <div v-else class="flex items-center justify-center h-full bg-charcoal/30">
          <div class="animate-spin rounded-full h-24 w-24 border-t-4 border-pearl border-opacity-70"></div>
        </div>
      </div>

      <div 
        :class="[
          'absolute top-0 right-0 h-full w-80 bg-charcoal/95 border-l border-pearl/20 flex flex-col overflow-y-auto transition-transform duration-300 z-40',
          showSidebar ? 'translate-x-0' : 'translate-x-full'
        ]"
      >
        <div class="p-6 border-b border-pearl/20">
          <h3 class="text-lg font-semibold text-pearl mb-4">Category Filters</h3>
          
          <div class="space-y-3">
            <div
              v-for="category in categories"
              :key="category.name"
              class="flex items-center justify-between p-3 rounded-lg hover:bg-pearl/5 transition-colors group"
            >
              <div class="flex items-center space-x-3">
                <div :class="[category.colorClass, 'w-3 h-3 rounded-full']"></div>
                <div>
                  <span class="text-pearl font-medium">{{ category.label }}</span>
                </div>
              </div>
              <button
                @click="toggleCategory(category.name)"
                :class="[
                  'relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none',
                  category.visible ? 'bg-pearl' : 'bg-charcoal border border-pearl/30'
                ]"
              >
                <span
                  :class="[
                    'inline-block h-4 w-4 transform rounded-full transition-transform flex items-center justify-center',
                    category.visible ? 'translate-x-6 bg-charcoal' : 'translate-x-1 bg-pearl/50'
                  ]"
                >
                  <Eye v-if="category.visible" class="w-2 h-2 text-pearl" />
                  <EyeOff v-else class="w-2 h-2 text-charcoal" />
                </span>
              </button>
            </div>
          </div>
        </div>

        <div class="flex-1 p-6">
          <h3 class="text-lg font-semibold text-pearl mb-4">Nearest Places</h3>
          
          <div v-if="loading" class="flex items-center justify-center h-32">
            <div class="animate-spin rounded-full h-12 w-12 border-t-4 border-pearl border-opacity-70"></div>
          </div>

          <div v-else-if="Object.keys(stats).length === 0" class="flex items-center justify-center h-32 text-ash">
            <p>No data available</p>
          </div>

          <div v-else class="space-y-6">
            <div
              v-for="(categoryStats, categoryName) in stats"
              :key="categoryName"
              v-show="getCategoryByName(categoryName)?.visible"
              class="bg-charcoal/50 rounded-lg p-4 border border-pearl/10 animate-fade-in-up"
            >
              <div class="flex items-center space-x-2 mb-3">
                <div :class="[getCategoryByName(categoryName)?.colorClass, 'w-3 h-3 rounded-full']"></div>
                <h4 class="font-semibold text-pearl">{{ getCategoryByName(categoryName)?.label || categoryName }}</h4>
                <span class="text-ash text-sm">({{ categoryStats.length }})</span>
              </div>
              
              <div class="space-y-2">
                <div
                  v-for="(place, index) in categoryStats"
                  :key="`${categoryName}-${index}`"
                  class="p-3 bg-charcoal/80 rounded-lg hover:bg-pearl/5 transition-colors cursor-pointer"
                  @click="highlightPlace(place)"
                >
                  <div class="font-medium text-pearl text-sm mb-1">{{ place.name }}</div>
                  <div class="flex justify-between items-center text-xs text-ash">
                    <span>{{ place.distance }}m away</span>
                    <span>~{{ place.walk_time }} min walk</span>
                  </div>
                </div>
                
                <div v-if="categoryStats.length === 0" class="text-ash text-sm italic p-3">
                  No {{ getCategoryByName(categoryName)?.label?.toLowerCase() || categoryName }} found nearby
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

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
  animation: fadeInUp 0.6s ease-out both;
}

.overflow-y-auto::-webkit-scrollbar {
  width: 6px;
}

.overflow-y-auto::-webkit-scrollbar-track {
  background: rgba(0, 0, 0, 0.1);
  border-radius: 2px;
}

.overflow-y-auto::-webkit-scrollbar-thumb {
  background: #f0f0f0;
  border-radius: 2px;
}

.overflow-y-auto::-webkit-scrollbar-thumb:hover {
  background: #f0f0f0;
}
</style>