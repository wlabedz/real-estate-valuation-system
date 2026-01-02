<template>
  <div class="bg-pearl w-full rounded-lg p-6 shadow-md">
    <h3 class="text-lg font-semibold mb-4 text-charcoal border-b border-charcoal/20 pb-2">Price History</h3>
    <div class="h-64 w-full">
      <Line :data="chartData" :options="options" />
    </div>
    <div class="mt-4 flex justify-between text-sm text-charcoal/70">
      <span>Current Price: <strong class="text-charcoal">{{ formatPrice(currentPrice) }}</strong></span>
      <span>Total Records: <strong class="text-charcoal">{{ history.length }}</strong></span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  LineElement,
  CategoryScale,
  LinearScale,
  PointElement,
  Filler
} from 'chart.js'

ChartJS.register(Title, Tooltip, Legend, LineElement, CategoryScale, LinearScale, PointElement, Filler)

const props = defineProps({
  history: {
    type: Array,
    default: () => []
  }
})

const currentPrice = computed(() => {
  return props.history.length > 0 ? props.history[props.history.length - 1].price : 0
})

const formatPrice = (price) => {
  return new Intl.NumberFormat('pl-PL', {
    style: 'currency',
    currency: 'PLN',
    maximumFractionDigits: 0
  }).format(price)
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('pl-PL', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric'
  })
}

const chartData = computed(() => ({
  labels: props.history.map(h => formatDate(h.createdAt)),
  datasets: [{
    label: 'Price (PLN)',
    data: props.history.map(h => h.price),
    borderColor: '#059669', 
    backgroundColor: 'rgba(5, 150, 105, 0.1)', 
    pointBackgroundColor: '#059669',
    pointBorderColor: '#ffffff',
    pointBorderWidth: 2,
    pointRadius: 6,
    pointHoverRadius: 8,
    tension: 0.4,
    fill: true,
    borderWidth: 3
  }]
}))

const options = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  interaction: {
    intersect: false,
    mode: 'index'
  },
  plugins: {
    legend: {
      display: true,
      position: 'top',
      labels: {
        color: '#374151',
        font: {
          size: 12,
          weight: 'bold'
        },
        usePointStyle: true,
        pointStyle: 'circle'
      }
    },
    tooltip: {
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      titleColor: '#ffffff',
      bodyColor: '#ffffff',
      borderColor: '#059669',
      borderWidth: 1,
      cornerRadius: 8,
      displayColors: false,
      callbacks: {
        label: function(context) {
          return `Price: ${formatPrice(context.parsed.y)}`
        }
      }
    }
  },
  scales: {
    x: {
      grid: {
        display: true,
        color: 'rgba(55, 65, 81, 0.1)'
      },
      ticks: {
        color: '#6B7280',
        font: {
          size: 11
        }
      }
    },
    y: {
      beginAtZero: false,
      grid: {
        display: true,
        color: 'rgba(55, 65, 81, 0.1)'
      },
      ticks: {
        color: '#6B7280',
        font: {
          size: 11
        },
        callback: function(value) {
          return formatPrice(value)
        }
      }
    }
  },
  elements: {
    point: {
      hoverBorderWidth: 3
    }
  }
}))
</script>