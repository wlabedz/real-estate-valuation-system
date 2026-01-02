<template>
  <div id="map" class="h-full w-full rounded-lg"></div>
</template>

<script setup>
import { onMounted, watch, onUnmounted, nextTick } from 'vue'
import L from 'leaflet'

const props = defineProps({ 
  lat: Number, 
  lng: Number,
  zoom: {
    type: Number,
    default: 15
  }
})

const emit = defineEmits(['map-loaded'])

let map = null
let currentMarker = null

const initializeMap = async () => {
  await nextTick()
  
  if (map) {
    map.remove()
  }
  
  map = L.map('map').setView([props.lat, props.lng], props.zoom)
  
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors',
    maxZoom: 19
  }).addTo(map)
  
  currentMarker = L.marker([props.lat, props.lng]).addTo(map)
  
  setTimeout(() => {
    if (map) {
      map.invalidateSize()
      map.setView([props.lat, props.lng], props.zoom)
    }
  }, 100)
  
  emit('map-loaded')
}

onMounted(() => {
  initializeMap()
})

watch(() => [props.lat, props.lng], async ([newLat, newLng]) => {
  if (map && newLat && newLng) {
    if (currentMarker) {
      map.removeLayer(currentMarker)
    }
    
    map.setView([newLat, newLng], props.zoom)
    currentMarker = L.marker([newLat, newLng]).addTo(map)
    
    setTimeout(() => {
      if (map) {
        map.invalidateSize()
      }
    }, 100)
  }
}, { immediate: false })

onUnmounted(() => {
  if (map) {
    map.remove()
    map = null
  }
})
</script>

<style scoped>
#map {
  height: 100%;
  width: 100%;
}

:global(.leaflet-marker-icon) {
  margin-left: -12px !important;
  margin-top: -41px !important;
}
</style>