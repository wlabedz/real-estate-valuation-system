<template>
  <div id="map" class="w-full  h-3/4 rounded-md shadow-md"></div>
</template>

<script setup>
import { nextTick, watchEffect } from 'vue';
import L from 'leaflet';
import { useMapStore } from '@/stores/MapStore';

const mapStore = useMapStore();

let map;
let marker;

watchEffect(async () => {
  const { lat, lng } = mapStore.location;
  const visible = mapStore.isVisible;

  if (visible && lat && lng) {
    await nextTick();

    const mapContainer = document.getElementById('map');
    if (!mapContainer) {
      console.warn('Map container not found');
      return;
    }

    if (!map) {
      map = L.map(mapContainer).setView([lat, lng], 13);

      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors'
      }).addTo(map);

      marker = L.marker([lat, lng]).addTo(map);
    } else {
      map.setView([lat, lng], 16);
      marker.setLatLng([lat, lng]);
    }

    setTimeout(() => map.invalidateSize(), 300);
  }
});
</script>

<style scoped>
#map {
  width: 100%;
}
</style>
