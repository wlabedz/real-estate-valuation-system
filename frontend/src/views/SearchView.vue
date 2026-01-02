<template>
  <div class="flex justify-center items-center bg-pearl p-8 min-h-screen">
    <div class="bg-smoke animate-fade-in-up rounded-2xl shadow-lg p-10 w-full  space-y-6 transition-all duration-500"
    :class="mapStore.isVisible ? 'max-w-full' : 'max-w-4xl'">

      <h1 class="text-charcoal text-4xl text-center mb-6">
        Check your property value
      </h1>

      <div class="grid gap-8 transition-all duration-500"
           :class="mapStore.isVisible ? 'grid-cols-1 lg:grid-cols-[1fr_3fr]' : 'grid-cols-1'">

        <div :class="mapStore.isVisible ? '' : 'w-full col-span-full transition-all duration-500'">
          <SearchForm />
        </div>

        <div v-if="mapStore.isVisible" class="flex flex-col items-center transition-opacity mt-12 duration-500 animate-fade-in">

          <NewMap :initialLat="lat" :initialLon="lng" :address="address"/>

          <div v-if="mapStore.isPriceVisible" class="w-full flex flex-col items-center justify-center mt-6 text-center">
  <hr class="my-4 w-3/4 border-t border-charcoal" />
  <p class="text-charcoal text-lg">The estimated price of your property is:</p>

  <div class="mt-4">
    <p class="text-charcoal text-2xl font-bold">{{ Intl.NumberFormat('pl-PL').format(mapStore.price) }} PLN</p>

    <button
              v-if="mapStore.barPlot && mapStore.waterfallPlot"
              @click="showAnalysisModal = true"
              class="mt-6 px-3 bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300"
            >
              View Detailed Analysis
            </button>
  </div>
</div>
<div v-else class="flex mt-8 flex-col text-charcoal justify-center items-center">
      <svg class="animate-spin h-8 w-8 text-charcoal" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
      </svg>
      <p class="text-charcoal text-lg mt-1">Loading...</p>
    </div>
        </div>
        
      </div>

    </div>

    <Teleport to="body">
      <Transition name="modal">
        <div
          v-if="showAnalysisModal"
          class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black bg-opacity-50"
          @click.self="showAnalysisModal = false"
        >
          <div class="bg-charcoal rounded-2xl shadow-2xl w-full max-w-[95vw] max-h-[95vh] overflow-hidden flex flex-col">
            <div class="flex items-center justify-between p-6 border-b border-driftwood">
              <h2 class="text-3xl font-semibold text-driftwood">Detailed Price Analysis</h2>
              <button
                @click="showAnalysisModal = false"
                class="text-driftwood"
              >
                <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div class="flex-1 overflow-y-auto p-6 space-y-8">
              <div class="bg-white rounded-xl p-6 shadow-sm">
                <h3 class="text-2xl font-semibold text-charcoal mb-4">Feature Contributions</h3>
                <p class="text-gray-600 mb-4">
                  This chart shows how each feature contributes to increasing (red) or decreasing (blue) the property price.
                </p>
                <div class="flex justify-center">
                  <img
                    :src="`data:image/png;base64,${mapStore.barPlot}`"
                    alt="SHAP Bar Plot"
                    class="max-w-full h-auto rounded-lg"
                  />
                </div>
              </div>

              <div class="bg-white rounded-xl p-6 shadow-sm">
                <h3 class="text-2xl font-semibold text-charcoal mb-4">Waterfall Analysis</h3>
                <p class="text-gray-600 mb-4">
                  This chart shows the step-by-step calculation from the base value to the final predicted price.
                </p>
                <div class="flex justify-center">
                  <img
                    :src="`data:image/png;base64,${mapStore.waterfallPlot}`"
                    alt="SHAP Waterfall Plot"
                    class="max-w-full h-auto rounded-lg"
                  />
                </div>
              </div>

              <div class="bg-blue-50 border-l-4 border-blue-500 p-6 rounded-r-xl">
                <h4 class="text-lg font-semibold text-blue-900 mb-2">Understanding the Analysis</h4>
                <ul class="space-y-2 text-blue-800">
                  <li class="flex items-start">
                    <span class="mr-2">•</span>
                    <span><strong>Base Value:</strong> The average property price in the dataset</span>
                  </li>
                  <li class="flex items-start">
                    <span class="mr-2">•</span>
                    <span><strong>Positive contributions (red):</strong> Features that increase the price</span>
                  </li>
                  <li class="flex items-start">
                    <span class="mr-2">•</span>
                    <span><strong>Negative contributions (blue):</strong> Features that decrease the price</span>
                  </li>
                  <li class="flex items-start">
                    <span class="mr-2">•</span>
                    <span><strong>Final Prediction:</strong> The sum of all contributions plus the base value</span>
                  </li>
                </ul>
              </div>
            </div>

            <div class="p-6 border-t border-driftwood flex justify-end">
              <button
                @click="showAnalysisModal = false"
                class="px-3 bg-driftwood py-2 rounded-lg text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:border-driftwood hover:text-driftwood bg-driftwood text-charcoal text-center transition duration-300"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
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

@keyframes fade-in {
  from { opacity: 0; transform: translateX(30px); }
  to { opacity: 1; transform: translateX(0); }
}

.animate-fade-in {
  animation: fade-in 0.5s ease-out;
}

.leaflet-container {
  z-index: 0 !important;
  position: relative;
}

</style>


<script setup>
import SearchForm from '@/components/organisms/SearchForm.vue';
import MapWidget from '@/components/organisms/MapWidget.vue';
import { useMapStore } from '@/stores/MapStore';
import NewMap from '@/components/organisms/NewMap.vue';
import { ref, watchEffect } from 'vue';

const mapStore = useMapStore();


const lat = ref(0);
const lng = ref(0);
const barPlot = ref(null);
const waterfallPlot = ref(null);
const showAnalysisModal = ref(false);
const address = ref('');
const loading = ref(true);

watchEffect(() => {
  lat.value = mapStore.location.lat;
  lng.value = mapStore.location.lng;
  address.value = mapStore.address;
  barPlot.value = mapStore.barPlot;
  waterfallPlot.value = mapStore.waterfallPlot;
  loading.value = mapStore.loading;
});
</script>

<style scoped>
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