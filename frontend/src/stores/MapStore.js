import { defineStore } from 'pinia';
import { ref } from 'vue';

export const useMapStore = defineStore('map', () => {
  const isVisible = ref(false);
  const address = ref('');
  const price = ref(0);
  const barPlot = ref(null);
  const waterfallPlot = ref(null);
  const setBarPlot = (plot) => {
    barPlot.value = plot;
  };
  const setWaterfallPlot = (plot) => {
    waterfallPlot.value = plot;
  };
  const isPriceVisible = ref(false);
  const location = ref({ lat: null, lng: null });
  const loading = ref(false);
  const setLoading = (arg) => {
    loading.value = arg;
  };

  const setAddress = (newAddress) => {
    address.value = newAddress;
  };

  const setLatitude = (lat) => {
    location.value.lat = lat;
  };

  const setLongitude = (lng) => {
    location.value.lng = lng;
  };

  const toggleVisibility = () => {
    isVisible.value = !isVisible.value;
  };

  const setVisible = () => {
    isVisible.value = true;
  };
  
  const showPrice = () => {
    isPriceVisible.value = true;
  };

  const setPrice = (newPrice) => {
    price.value = newPrice;
  }

  return {
    isVisible,
    isPriceVisible,
    location,
    address,
    setAddress,
    price,
    setLatitude,
    setLongitude,
    toggleVisibility,
    setVisible,
    showPrice,
    setPrice,
    setLoading,
    loading,
    waterfallPlot,
    barPlot,
    setBarPlot,
    setWaterfallPlot
  };
});
