<template>
  <div class="relative w-full mx-auto rounded-xl">

    <div
      v-if="!expanded"
      class="relative cursor-pointer overflow-hidden rounded-xl w-full bg-pearl"
      @click="expanded = true"
    >

      <div v-if="chartHtml" class="w-full h-[250px] relative">
        <iframe
          :key="chartKey"
          :srcdoc="chartHtml"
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
          <font-awesome-icon icon="chart-line" class="text-4xl mb-2" />
          <h3 class="text-xl font-bold mb-1">Market Trends Analysis</h3>
          <p class="text-sm opacity-90 mb-4">Price evolution & market dynamics</p>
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
        class="fixed inset-0 z-50 bg-black bg-opacity-90 flex items-center justify-center p-4"
      >

        <button
          class="absolute top-0 right-0 z-50 px-4 py-4 text-pearl"
          @click="expanded = false"
        >
          <font-awesome-icon icon="circle-xmark" class="text-2xl" />
        </button>

        <div class="relative flex w-full space-x-4 h-full max-h-[90vh] max-w-[90vw] rounded-xl">

          <div class="w-80  h-full py-6 bg-charcoal rounded-xl border border-pearl text-pearl flex flex-col">
            <div class="flex items-center mb-6 px-6">
              <font-awesome-icon icon="chart-line" class="text-2xl mr-3 text-driftwood" />
              <h2 class="text-xl font-bold">Market Trends</h2>
            </div>
            <div class="overflow-y-auto px-6">

                <div class="mb-6 ">
                <h3 class="font-semibold mb-3 text-driftwood">Analysis Type</h3>
                <div class="space-y-2">
                    <button
                    v-for="type in chartTypes"
                    :key="type.value"
                    @click="selectChartType(type.value)"
                    class="w-full p-3 rounded-lg text-left transition-all hover:bg-pearl/10"
                    :class="{
                        'bg-pearl/20 border border-pearl/30': selectedChartType === type.value,
                        'bg-charcoal/50': selectedChartType !== type.value
                    }"
                    >
                    <div class="flex items-center">
                        <font-awesome-icon :icon="type.icon" class="mr-3 text-sm" />
                        <div>
                        <div class="font-medium text-sm">{{ type.name }}</div>
                        <div class="text-xs text-gray-400">{{ type.description }}</div>
                        </div>
                    </div>
                    </button>
                </div>
                </div>


                <div class="mb-6">
                <h3 class="font-semibold mb-3 text-driftwood">Districts to Compare</h3>
                <div class="text-xs text-gray-400 mb-2">{{ selectedDistricts.length }}/8 selected</div>
                

                <div class="flex gap-2 mb-3">
                    <button
                    @click="selectTopPerformers"
                    class="px-3 py-1 text-xs bg-green-600/20 text-green-400 rounded hover:bg-green-600/30"
                    >
                    Top 5
                    </button>
                    <button
                    @click="selectBottomPerformers"
                    class="px-3 py-1 text-xs bg-red-600/20 text-red-400 rounded hover:bg-red-600/30"
                    >
                    Bottom 5
                    </button>
                    <button
                    @click="clearSelection"
                    class="px-3 py-1 text-xs bg-gray-600/20 text-gray-400 rounded hover:bg-gray-600/30"
                    >
                    Clear
                    </button>
                </div>


                <div class="flex-1 overflow-y-auto max-h-48 border border-pearl/20 rounded-lg">
                    <div
                    v-for="district in sortedDistricts"
                    :key="district.kod_sim"
                    @click="toggleDistrict(district.kod_sim)"
                    class="flex items-center justify-between p-2 hover:bg-pearl/10 cursor-pointer border-b border-pearl/10 last:border-b-0"
                    :class="{
                        'bg-pearl/20': selectedDistricts.includes(district.kod_sim)
                    }"
                    >
                    <div class="flex-1">
                        <div class="text-sm font-medium">{{ district.nazwa_sim }}</div>
                        <div class="text-xs flex items-center space-x-2">
                        <span class="text-gray-400">{{ district.current_price_m2?.toFixed(0) || 'N/A' }} PLN/m²</span>
                        <span
                            class="font-medium"
                            :class="{
                            'text-green-400': district.price_change_pct > 0,
                            'text-red-400': district.price_change_pct < 0,
                            'text-gray-400': district.price_change_pct === 0
                            }"
                        >
                            {{ district.price_change_pct > 0 ? '+' : '' }}{{ district.price_change_pct?.toFixed(1) || '0' }}%
                        </span>
                        </div>
                    </div>
                    <div class="ml-2">
                        <input
                        type="checkbox"
                        :checked="selectedDistricts.includes(district.kod_sim)"
                        @click.stop
                        class="w-4 h-4 text-driftwood"
                        />
                    </div>
                    </div>
                </div>
                </div>


                <div v-if="summaryStats?.market_overview" class="mt-auto">
                <h3 class="font-semibold mb-3 text-driftwood">Market Overview</h3>
                <div class="grid grid-cols-2 gap-3 text-sm">
                    <div class="bg-charcoal/50 p-2 rounded">
                    <div class="text-xs text-gray-400">Avg Change</div>
                    <div
                        class="font-bold"
                        :class="{
                        'text-green-400': summaryStats.market_overview.avg_price_change > 0,
                        'text-red-400': summaryStats.market_overview.avg_price_change < 0
                        }"
                    >
                        {{ summaryStats.market_overview.avg_price_change?.toFixed(1) }}%
                    </div>
                    </div>
                    <div class="bg-charcoal/50 p-2 rounded">
                    <div class="text-xs text-gray-400">Volatility</div>
                    <div class="font-bold text-orange-400">
                        {{ summaryStats.market_overview.avg_volatility?.toFixed(1) }}%
                    </div>
                    </div>
                    <div class="bg-charcoal/50 p-2 rounded">
                    <div class="text-xs text-gray-400">Markets Up</div>
                    <div class="font-bold text-green-400">
                        {{ summaryStats.market_overview.total_markets_up }}
                    </div>
                    </div>
                    <div class="bg-charcoal/50 p-2 rounded">
                    <div class="text-xs text-gray-400">Markets Down</div>
                    <div class="font-bold text-red-400">
                        {{ summaryStats.market_overview.total_markets_down }}
                    </div>
                    </div>
                </div>
                </div>
            </div>
            </div>


            <div class="flex-1 overflow-y-auto h-full bg-charcoal rounded-xl border border-pearl overflow-hidden">
                <div v-if="loading" class="flex items-center justify-center h-full">
                <div class="text-center">
                    <div class="animate-spin rounded-full h-16 w-16 border-t-4 border-pearl border-opacity-70 mx-auto mb-4"></div>
                    <div class="text-pearl">Analyzing market trends...</div>
                </div>
                </div>
                
                <div v-else-if="chartHtml" class="w-full h-full">
                <iframe
                    :key="chartKey"
                    :srcdoc="chartHtml"
                    class="w-full overflow-y-auto h-full justify-center items-center"
                    frameborder="0"
                ></iframe>
                </div>
                
                <div v-else class="flex items-center justify-center h-full text-pearl">
                <div class="text-center">
                    <font-awesome-icon icon="chart-line" class="text-4xl mb-4 text-gray-400" />
                    <div>No data available</div>
                </div>
                </div>
            </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, nextTick } from 'vue';
import { getElementAtEvent } from 'vue-chartjs';


const expanded = ref(false);
const loading = ref(false);
const chartHtml = ref(null);
const chartKey = ref(0);
const selectedChartType = ref('price_trends');
const selectedDistricts = ref([]);
const districtMetrics = ref([]);
const summaryStats = ref(null);


const chartTypes = ref([
  {
    value: 'overall_chart',
    name: 'Overall Market',
    description: 'Market trends across Kraków without district comparison',
    icon: 'globe'
  },
  {
    value: 'price_trends',
    name: 'Price Trends',
    description: 'Compare price evolution over time',
    icon: 'chart-line'
  },
  {
    value: 'market_activity',
    name: 'Market Activity',
    description: 'Price vs offer count analysis',
    icon: 'chart-area'
  },
  {
    value: 'volatility_analysis',
    name: 'Risk Analysis',
    description: 'Volatility vs returns scatter',
    icon: 'chart-bar'
  },
  {
    value: 'momentum_heatmap',
    name: 'Momentum Map',
    description: 'Current market momentum heatmap',
    icon: 'fire'
  }
]);


const sortedDistricts = computed(() => {
  if (!districtMetrics.value?.length) return [];
  return [...districtMetrics.value].sort((a, b) => {
    return (b.price_change_pct || 0) - (a.price_change_pct || 0);
  });
});


const generateDashboard = async (val) => {
  if (loading.value) return;
  
  loading.value = true;
  chartHtml.value = null;
  
  try {
    const response = await fetch('http://127.0.0.1:5000/dashboard/market_trends', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        selected_districts: selectedDistricts.value,
        first: val || false,
        chart_type: selectedChartType.value,
        include_stats: true
      }),
    });
    
    const data = await response.json();
    
    if (data.success) {
      await nextTick();
      chartHtml.value = data.chart_html;
      districtMetrics.value = data.district_metrics || [];
      summaryStats.value = data.summary_stats;
      chartKey.value++;
      
      if (val && selectedDistricts.value.length === 0 && districtMetrics.value.length > 0) {
        const sorted = [...districtMetrics.value]
          .sort((a, b) => Math.abs(b.price_change_pct || 0) - Math.abs(a.price_change_pct || 0));
        selectedDistricts.value = sorted.slice(0, 6).map(d => d.kod_sim);
      }
    } else {
      console.error('Failed to generate dashboard');
    }
  } catch (error) {
    console.error('Error generating dashboard:', error);
  } finally {
    loading.value = false;
  }
};

const selectChartType = (type) => {
  if (selectedChartType.value !== type) {
    selectedChartType.value = type;
    generateDashboard();
  }
};

const toggleDistrict = (kodSim) => {
  const index = selectedDistricts.value.indexOf(kodSim);
  if (index === -1) {
    if (selectedDistricts.value.length < 8) {
      selectedDistricts.value.push(kodSim);
    }
  } else {
    selectedDistricts.value.splice(index, 1);
  }
};

const selectTopPerformers = () => {
  if (districtMetrics.value.length === 0) return;
  const top = [...districtMetrics.value]
    .sort((a, b) => (b.price_change_pct || 0) - (a.price_change_pct || 0))
    .slice(0, 5)
    .map(d => d.kod_sim);
  selectedDistricts.value = top;
};

const selectBottomPerformers = () => {
  if (districtMetrics.value.length === 0) return;
  const bottom = [...districtMetrics.value]
    .sort((a, b) => (a.price_change_pct || 0) - (b.price_change_pct || 0))
    .slice(0, 5)
    .map(d => d.kod_sim);
  selectedDistricts.value = bottom;
};

const clearSelection = () => {
  selectedDistricts.value = [];
  generateDashboard();
};


watch(selectedDistricts, () => {
  if (expanded.value && selectedDistricts.value.length > 0) {
    generateDashboard();
  }
}, { deep: true });

watch(expanded, (newValue) => {
  if (newValue && !chartHtml.value) {
    generateDashboard();
  }
});


onMounted(() => {
  generateDashboard(true);
});
</script>

<style scoped>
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

input[type="checkbox"] {
  accent-color: #facc15;
  border-radius: 0.25rem;
}


</style>