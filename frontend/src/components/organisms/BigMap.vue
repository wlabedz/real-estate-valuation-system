<template>
  <div class="relative w-full mx-auto rounded-xl">
    <div
      v-if="!expanded"
      class="relative cursor-pointer overflow-hidden rounded-xl w-full bg-pearl"
      @click="expanded = true"
    >
      <div v-if="mapHtml" class="w-full h-[250px] relative">
        <iframe
          :key="mapKey"
          :srcdoc="mapHtml"
          class="w-full h-full"
          frameborder="0"
        ></iframe>
        <div class="absolute inset-0 bg-smoke"></div>
      </div>
      
      <div v-else class="flex items-center justify-center w-full h-[250px]">
        <div class="animate-spin rounded-full h-16 w-16 border-t-4 border-charcoal border-opacity-70"></div>
      </div>

      <div class="absolute inset-0 flex flex-col items-center justify-center bg-black bg-opacity-40">
        <div class="text-white text-center p-4">
          <font-awesome-icon icon="location-dot" class="text-4xl mb-2" />
          <h3 class="text-xl font-bold mb-1">Interactive Price Map</h3>
          <p class="text-sm opacity-90 mb-4">Discover the most affordable and most expensive neighbourhoods</p>
          <div class="flex justify-center items-center space-x-2 text-lg font-semibold">
            <font-awesome-icon icon="expand" />
            <span>Click to explore</span>
          </div>
        </div>
      </div>
    </div>

    <transition name="fade">
      <div
        v-if="expanded"
        class="fixed inset-0 z-50 bg-black bg-opacity-80 flex items-center justify-center p-4"
      >
        <button
          class="absolute top-0 right-0 z-50 px-4 py-4 text-pearl"
          @click="expanded = false"
        >
          <font-awesome-icon icon="circle-xmark" class="text-2xl" /> 
        </button>
        
        <div class="relative flex w-full space-x-2 h-full max-h-[90vh] max-w-[90vw] rounded-xl shadow-lg">
       
          <div v-if="stats" class="w-1/2 lg:w-1/4 h-full p-4 bg-charcoal rounded-xl border border-pearl text-pearl flex flex-col">
            <h2 class="text-xl font-bold mb-4">Statistics</h2>

        
            <div class="mb-4">
              <h3 class="font-semibold text-yellow-400">Most Expensive</h3>
              <p>{{ mostExpensive.nazwa_sim }} - 
                 {{ !isNaN(mostExpensive.avg_price_m2) ? Number(mostExpensive.avg_price_m2).toFixed(0) : 'No data' }} PLN/m²
              </p>
              <h3 class="font-semibold text-green-400 mt-2">Cheapest</h3>
              <p>{{ cheapest.nazwa_sim }} - 
                 {{ !isNaN(cheapest.avg_price_m2) ? Number(cheapest.avg_price_m2).toFixed(0) : 'No data' }} PLN/m²
              </p>
            </div>

         
            <h3 class="font-semibold mb-2">All districts</h3>
            <hr class="border border-pearl w-full" />
            <div class="flex-1 overflow-y-auto mt-2">
              <ul class="space-y-1 text-sm">
                <li
                  v-for="(item, index) in stats"
                  @click="refresh(item.ogc_fid)"
                  :key="index"
                  class="p-3 bg-charcoal/80 rounded-lg hover:bg-pearl/5 transition-colors cursor-pointer"
                  :class="{
                    '!text-gray-400 italic': item.avg_price_m2 == null || isNaN(item.avg_price_m2),
                    '!text-green-400 font-bold': item.avg_price_m2 === minPrice,
                    '!text-yellow-400 font-bold': item.avg_price_m2 === maxPrice,
                    '!text-pearl text-opacity-80': item.avg_price_m2 != null && item.avg_price_m2 !== minPrice && item.avg_price_m2 !== maxPrice
                  }"
                >
                  {{ item.nazwa_sim }} - 
                  {{ item.avg_price_m2 != null && !isNaN(item.avg_price_m2) ? Number(item.avg_price_m2).toFixed(0) : 'No data' }} PLN/m²
                </li>
              </ul>
            </div>
          </div>

  
          <div v-if="!loading && mapHtml" class="w-1/2 lg:w-3/4 h-full">
    <iframe
      :key="mapKey"
      :srcdoc="mapHtml"
      class="w-full h-full rounded-xl"
      frameborder="0"
    ></iframe>
</div>

<div v-if="loading" class="w-1/2 lg:w-3/4 h-full flex justify-center items-center">
    <div class="animate-spin rounded-full h-32 w-32 border-t-4 border-pearl border-opacity-70"></div>
</div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue';

const mapHtml = ref(null);
const mapKey = ref(0);
const stats = ref([]);
const loading = ref(false);
const expanded = ref(false);
const show = ref(null)

const refresh = (id) => {
  show.value = id;
  generateMap();
}

const mostExpensive = computed(() => {
  if (!stats.value.length) return {};
  return stats.value.reduce((prev, curr) => 
    Number(curr.avg_price_m2 || 0) > Number(prev.avg_price_m2 || 0) ? curr : prev,
    stats.value[0]
  );
});
const cheapest = computed(() => {
  if (!stats.value.length) return {};
  return stats.value.reduce((prev, curr) => 
    Number(curr.avg_price_m2 || Infinity) < Number(prev.avg_price_m2 || Infinity) ? curr : prev,
    stats.value[0]
  );
});

const minPrice = computed(() => {
  const val = cheapest.value.avg_price_m2;
  return val != null && !isNaN(val) ? Number(val) : null;
});
const maxPrice = computed(() => {
  const val = mostExpensive.value.avg_price_m2;
  return val != null && !isNaN(val) ? Number(val) : null;
});



const generateMap = async () => {
  if (loading.value) return;
  loading.value = true;
  mapHtml.value = null;
  try {
    const response = await fetch('http://127.0.0.1:5000/main_map', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        "show" : show.value
      }),
    });
    const data = await response.json();
    if (data.success) {
      await nextTick();
      mapHtml.value = data.html;
      stats.value = typeof data.stats === "string" ? JSON.parse(data.stats) : data.stats;
      mapKey.value++;
    }
  } catch {
    console.error('Failed to generate map');
  } finally {
    loading.value = false;
  }
};

onMounted(generateMap);
onUnmounted(() => {
  mapHtml.value = null;
  stats.value = [];
});
</script>

<style>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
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
