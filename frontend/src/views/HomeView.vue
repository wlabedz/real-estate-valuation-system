<template>
  <div class="flex flex-col justify-center">
    <section class="text-center pt-16 pb-8 px-6 bg-pearl">
  <h1 class="text-4xl md:text-5xl font-bold text-charcoal mb-4">Online Property Valuation</h1>
  <p class="text-lg md:text-xl text-gray-700 max-w-2xl mx-auto">
    Our platform helps you quickly and effectively estimate the value of real estate in Kraków, based on various factors, market data, and technical parameters.
  </p>
</section>


    <RouterLink to="/search" class="text-center">
      <button class="w-4/5 mb-4 bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300">
        <font-awesome-icon icon="magnifying-glass" class="mr-2" />
        Search
      </button>
    </RouterLink>

    <hr class="border-t-2 border-charcoal w-4/5 mx-auto" />
    <section class="px-10 py-6">
      <h2 class="text-3xl font-semibold text-charcoal mb-8 text-center">Statistics</h2>
      <div class="flex flex-col md:flex-row md:space-x-6 space-y-6 md:space-y-0">
        <BigMap />
      <Dashboard />
      </div>

    </section>

    <hr class="border-t-2 border-charcoal w-4/5 mx-auto" />

    <section class="!mt-0 px-10 py-10">
  <div class="grid md:grid-cols-3 gap-4">
    <div class="bg-smoke border border-2 border-charcoal p-6 rounded-xl shadow text-center">
      <font-awesome-icon icon="chart-line" class="text-4xl mb-4 text-charcoal" />
      <h3 class="text-lg font-semibold text-charcoal mb-2">Market Analysis</h3>
      <p class="text-sm text-charcoal">Real-time market data collected from multiple sources, enabling accurate valuations.</p>
    </div>
    <div class="bg-smoke border border-2 border-charcoal p-6 rounded-xl shadow text-center">
      <font-awesome-icon icon="map-location-dot" class="text-4xl mb-4 text-charcoal" />
      <h3 class="text-lg font-semibold text-charcoal mb-2">Location Map</h3>
      <p class="text-sm text-charcoal">An interactive map allows easy navigation and selection of points for analysis.</p>
    </div>
    <div class="bg-smoke border border-2 border-charcoal p-6 rounded-xl shadow text-center">
      <font-awesome-icon icon="money-bill-trend-up" class="text-4xl mb-4 text-charcoal" />
      <h3 class="text-lg font-semibold text-charcoal mb-2">Price Simulation</h3>
      <p class="text-sm text-charcoal">Enter property data and see the estimated value within seconds.</p>
    </div>
  </div>
</section>

  </div>
</template>

<script setup>
import BigMap from '@/components/organisms/BigMap.vue';
import Dashboard from '../components/organisms/Dashboard.vue';
</script>
