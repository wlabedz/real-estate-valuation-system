<template>
  <div class="flex flex-col justify-center">

    <section class="text-center pt-16 pb-8 px-6 bg-pearl">
      <h1 class="text-4xl md:text-5xl font-bold text-charcoal mb-4">About Our Platform</h1>
      <p class="text-lg md:text-xl text-gray-700 max-w-2xl mx-auto">
        We are dedicated to providing accurate and fast real estate valuations in Poland.  
        Our platform combines market data, advanced algorithms, and local insights to help you make the best decisions.
      </p>
    </section>

    <section class="grid md:grid-cols-4 gap-8 text-center px-10 py-10 !mt-0" >
      <div>
        <font-awesome-icon icon="bullseye" class="text-5xl text-charcoal mb-3" />
        <h3 class="font-semibold text-charcoal mb-1">Accuracy</h3>
        <p class="text-gray-600 text-sm">We leverage the latest market data for reliable estimates.</p>
      </div>
      <div>
        <font-awesome-icon icon="hand-holding-heart" class="text-5xl text-charcoal mb-3" />
        <h3 class="font-semibold text-charcoal mb-1">User-Friendly</h3>
        <p class="text-gray-600 text-sm">Simple interface for fast valuations.</p>
      </div>
      <div>
        <font-awesome-icon icon="balance-scale" class="text-5xl text-charcoal mb-3" />
        <h3 class="font-semibold text-charcoal mb-1">Transparency</h3>
        <p class="text-gray-600 text-sm">Clear explanations of valuation methods.</p>
      </div>
      <div>
        <font-awesome-icon icon="headset" class="text-5xl text-charcoal mb-3" />
        <h3 class="font-semibold text-charcoal mb-1">Support</h3>
        <p class="text-gray-600 text-sm">Dedicated customer support team.</p>
      </div>
    </section>

    <hr class="border-t-2 border-charcoal w-4/5 mx-auto" />

    <section class="!mt-0 px-10 py-10">
      <h2 class="text-3xl font-bold text-charcoal mb-8 text-center">How It Works</h2>
      <div class="grid md:grid-cols-4 gap-6 text-center">
        <div class="p-6 border border-charcoal rounded-lg">
          <font-awesome-icon icon="1" class="text-4xl mb-2 text-charcoal" />
          <h4 class="font-semibold mb-1">Step 1</h4>
          <p class="text-sm text-gray-700">Input your property details (location, size, etc.)</p>
        </div>
        <div class="p-6 border border-charcoal rounded-lg">
          <font-awesome-icon icon="2" class="text-4xl mb-2 text-charcoal" />
          <h4 class="font-semibold mb-1">Step 2</h4>
          <p class="text-sm text-gray-700">Our algorithm analyzes market data and comparable sales</p>
        </div>
        <div class="p-6 border border-charcoal rounded-lg">
          <font-awesome-icon icon="3" class="text-4xl mb-2 text-charcoal" />
          <h4 class="font-semibold mb-1">Step 3</h4>
          <p class="text-sm text-gray-700">You get an instant valuation report</p>
        </div>
        <div class="p-6 border border-charcoal rounded-lg">
          <font-awesome-icon icon="4" class="text-4xl mb-2 text-charcoal" />
          <h4 class="font-semibold mb-1">Step 4</h4>
          <p class="text-sm text-gray-700">Use it to sell, buy, or refinance with confidence</p>
        </div>
      </div>
    </section>

    <section class="text-center px-10 pb-10">
      <RouterLink to="/search" class="text-center">
      <button class="w-full mb-4 bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300">
        <font-awesome-icon icon="magnifying-glass" class="mr-2" />
        Search
      </button>
    </RouterLink>
    </section>
  </div>
</template>
