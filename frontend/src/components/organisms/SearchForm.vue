<template>
  <div class="flex items-center justify-center bg-smoke px-4">
    <form class="p-6 rounded bg-smoke w-full max-w-2xl space-y-6" @submit.prevent="handleSubmit">

      <div>
        <label for="location" class="label">Address</label>
        <input
          id="location"
          v-model="location"
          type="text"
          required
          placeholder="Put the address of your property here"
          class="input"
        />
      </div>

      <div class="grid grid-cols-1  gap-4" :class="mapStore.isVisible ? 'grid-cols-1' : 'sm:grid-cols-2'">
        <div>
          <label class="label">Area (m²)</label>
          <input v-model.number="area" type="number" required min="0" placeholder="e.g. 60" class="input" />
        </div>
        <div>
          <label class="label">Rooms</label>
          <select v-model="rooms" required class="input">
            <option disabled value="">Select</option>
            <option 
              v-for="r in [1,2,3,4,5,6,7,8,9,10]" 
              :key="r" 
              :value="r"
            >    
              {{ r }}
            </option>
            <option :value="11">10+</option>
          </select>

        </div>
      </div>

      <div class="grid grid-cols-1  gap-4" :class="mapStore.isVisible ? 'grid-cols-1' : 'sm:grid-cols-2'">
        <div>
          <label class="label">Floor</label>
          <select v-model="floor" required class="input">
            <option disabled value="">Select</option>
            <option 
              v-for="r in [1,2,3,4,5,6,7,8,9,10]" 
              :key="r" 
              :value="r"
            >    
              {{ r }}
            </option>
            <option :value="11">10+</option>
          </select>

        </div>
        <div>
          <label class="label">Max. floor</label>
          <select v-model="max_floor" required class="input">
            <option disabled value="">Select</option>
            <option 
              v-for="r in [1,2,3,4,5,6,7,8,9,10]" 
              :key="r" 
              :value="r"
            >    
              {{ r }}
            </option>
            <option :value="11">10+</option>
          </select>

        </div>
      </div>

      <div class="grid grid-cols-1 gap-4" :class="mapStore.isVisible ? 'grid-cols-1' : 'sm:grid-cols-2'">
        <div>
          <label class="label">Year of construction</label>
          <input v-model.number="year" type="number" required min="1000" placeholder="e.g. 2010" class="input" />
        </div>
        <div>
          <label class="label">Rent (in PLN)</label>
          <input v-model.number="rent" type="number" required min="0" placeholder="e.g. 200" class="input" />
        </div>
      </div>

      <div class="grid grid-cols-1 gap-4" :class="mapStore.isVisible ? 'grid-cols-1' : 'sm:grid-cols-2'">
        <div>
          <label class="label">Market</label>
          <select v-model="market" required class="input">
            <option disabled value="">Select</option>
            <option value="pierwotny">Primary</option>
            <option value="wtórny">Secondary</option>
          </select>
        </div>
        <div>
          <label class="label">Condition</label>
          <select v-model="condition" required class="input">
            <option disabled value="">Select</option>
            <option value="do zamieszkania">Ready to move in</option>
            <option value="do wykończenia">Unfinished</option>
            <option value="do remontu">In need of renovation</option>
          </select>
        </div>
      </div>


      <div class="grid grid-cols-1 gap-4" :class="mapStore.isVisible ? 'grid-cols-1' : 'sm:grid-cols-2'">
        <div>
          <label class="label">Building type</label>
          <select v-model="type" required class="input">
            <option disabled value="">Select</option>
            <option value="blok">Block of flats</option>
            <option value="apartamentowiec">Apartment building</option>
            <option value="kamienica">Tenement house</option>
            <option value="dom wolnostojący">Terraced house</option>
            <option value="szeregowiec">Detached house</option>
            <option value="plomba">Infill building</option>
          </select>
        </div>

        <div>
          <label class="label">Heating</label>
          <select v-model="heating" required class="input">
            <option disabled value="">Select</option>
            <option value="elektryczne">Electric</option>
            <option value="gazowe">Gas</option>
            <option value="kotłownia">Boiler room</option>
            <option value="miejskie">District heating</option>
            <option value="piece kaflowe">Tiled stove</option>
            <option value="węglowe">Coal heating</option>
          </select>
        </div>

      </div>

      

      <div class="!mb-4">
        <label class="label !mb-4">Additional space:</label>
        <div class="w-full grid grid-cols-2 gap-2 mt-1" :class="mapStore.isVisible ? 'grid-cols-1' : 'sm:grid-cols-3 '">
          <label
            v-for="item in additionalSpace"
            :key="item"
            class="flex items-center space-x-2 text-sm"
          >
            <input type="checkbox" :value="item" v-model="space" class="checkbox" />
            <span>{{ item }}</span>
          </label>
        </div>
      </div>

      <div class="!mb-4">
        <label class="label !mb-4">Safety:</label>
        <div class="w-full grid grid-cols-2 gap-2 mt-1" :class="mapStore.isVisible ? 'grid-cols-1' : 'sm:grid-cols-3 '">
          <label
            v-for="item in safetyOptions"
            :key="item"
            class="flex items-center space-x-2 text-sm"
          >
            <input type="checkbox" :value="item" v-model="safety" class="checkbox" />
            <span>{{ item }}</span>
          </label>
        </div>
      </div>

      <div class="!mb-4">
        <label class="label !mb-4">Equipment:</label>
        <div class="w-full grid grid-cols-2 gap-2 mt-1" :class="mapStore.isVisible ? 'grid-cols-1' : 'sm:grid-cols-3 '">
          <label
            v-for="item in equipmentOptions"
            :key="item"
            class="flex items-center space-x-2 text-sm"
          >
            <input type="checkbox" :value="item" v-model="equipment" class="checkbox" />
            <span>{{ item }}</span>
          </label>
        </div>
      </div>

      <div class="!mb-4">
        <label class="label !mb-4">Media:</label>
        <div class="w-full grid grid-cols-2 gap-2 mt-1" :class="mapStore.isVisible ? 'grid-cols-1' : 'sm:grid-cols-3 '">
          <label
            v-for="item in mediaOptions"
            :key="item"
            class="flex items-center space-x-2 text-sm"
          >
            <input type="checkbox" :value="item" v-model="media" class="checkbox" />
            <span>{{ item }}</span>
          </label>
        </div>
      </div>

      <ErrorModal :isOpen="isModalOpen" :message="modalError" @close="closeModal" />

      <button
        type="submit"
        class="w-full bg-smoke py-2 text-base font-semibold rounded border-2 border-charcoal hover:bg-charcoal hover:text-smoke bg-smoke text-charcoal text-center transition duration-300"
      >
        <font-awesome-icon icon="magnifying-glass" class="mr-2" />
        Search
      </button>
    </form>
  </div>
</template>

<style scoped>
.input {
  @apply border border-charcoal p-2 rounded w-full focus:ring-2 focus:ring-charcoal outline-none transition placeholder-my-gray;
}
.label {
  @apply flex mb-1 text-sm font-medium justify-start  text-charcoal;
}
.checkbox {
  @apply accent-charcoal w-4 h-4 rounded focus:ring-charcoal;
}
</style>

<script setup>
import { ref } from 'vue';
import axios from 'axios';
import ErrorModal from '@/components/molecules/ErrorModal.vue';
import { useAuthStore } from '@/stores/AuthStore';
import { useMapStore } from '../../stores/MapStore';
import { useRouter } from 'vue-router';
import * as yup from 'yup';

const schema_geocoding = yup.object({
  location: yup.string().required("Address is required"),
});

const schema = yup.object({
  lat: yup.number().required("Latitude is required"),
  lon: yup.number().required("Longitude is required"),
  location: yup.string().required("Address is required"),

  area: yup
    .number()
    .typeError("Area must be a number")
    .required("Area is required")
    .positive("Area must be positive")
    .integer("Area must be an integer"),

  rooms: yup
    .string()
    .required("Rooms are required")
    .matches(/^(\d+|\d+\+)$/, "Invalid number of rooms"),

  floor: yup
    .string()
    .required("Floor is required")
    .matches(/^(\d+|\d+\+|0)$/, "Invalid floor"),

  max_floor: yup
    .string()
    .required("Max. floor is required")
    .matches(/^(\d+|\d+\+|0)$/, "Invalid max. floor"),

  year: yup
    .number()
    .typeError("Year must be a number")
    .required("Year of construction is required")
    .positive("Year must be a positive number")
    .integer("Year must be an integer")
    .max(new Date().getFullYear() + 10, "Year cannot be in the distant future"),
  
  rent: yup
    .number()
    .typeError("Rent must be a number")
    .required("Rent is required")
    .min(0, "Rent cannot be negative"),

  market: yup
    .string()
    .required("Market is required"),

  condition: yup
    .string()
    .required("Condition is required"),

  type: yup
    .string()
    .required("Building type is required"),

  heating: yup
    .string()
    .required("Heating type is required"),  
});

const equipmentOptions = [
  'Lift',
  'Furnished',
  'Air Conditioning',
  'Stove',
  'Oven',
  'Dishwasher',
  'Washing Machine',
  'TV',
  'Fridge'
];


const safetyOptions = [
  'Security roller shutters',
  'Burglar-proof doors/windows',
  'Intercom',
  'Security/CCTV',
  'Alarm',
  'Gated Community',
];

const mediaOptions = [
  'Internet',
  'TV'
];

const additionalSpace = [
  'Balcony',
  'Terrace',
  'Garden',
  'Parking',
  'Storage Room',
  'Basement'
]

const mapStore = useMapStore();
const authStore = useAuthStore();
const router = useRouter(); 
const isModalOpen = ref(false); 
const modalError = ref(''); 

mapStore.isVisible = false;
mapStore.isPriceVisible = false;
mapStore.location = { lat: null, lng: null };
mapStore.price = 0;
mapStore.setLoading(false);

const closeModal = () => {
  isModalOpen.value = false;
  modalError.value = '';
}


const location = ref('');
const area = ref(null);
const rooms = ref('');
const floor = ref('');
const max_floor = ref('');
const year = ref(null);
const rent = ref(null);
const market = ref('');
const condition = ref('');
const heating = ref('');
const type = ref('');
const equipment = ref([]);
const safety = ref([]);
const media = ref([]);
const space = ref([]);



const handleSubmit = async () => {
  mapStore.setLoading(true);
  mapStore.isPriceVisible = false;
  mapStore.price = 0;
  mapStore.barPlot = null;
  mapStore.waterfallPlot = null;
  
  try {
    const fields = [
      { name: 'location', value: location.value },
    ];

    for (const field of fields) {
      await schema_geocoding.fields[field.name].validate(field.value);
    }

    const newRequest = {
      message: location.value
    }

    const response = await axios.post('/api/geocode', newRequest);
    
    console.log('Geocoding response:', response.data); 

    const lon = response.data.lon;
    const lat = response.data.lat;

    const fields_ = [
      { name: 'lat', value: lat },
      { name: 'lon', value: lon },
      { name: 'location', value: location.value },
      { name: 'area', value: area.value },
      { name: 'rooms', value: rooms.value },
      { name: 'floor', value: floor.value },
      { name: 'max_floor', value: max_floor.value },
      { name: 'year', value: year.value },
      { name: 'rent', value: rent.value },
      { name: 'market', value: market.value },
      { name: 'condition', value: condition.value },
      { name: 'heating', value: heating.value },
      { name: 'type', value: type.value }
    ];

    for (const field of fields_) {
      await schema.fields[field.name].validate(field.value);
    }

    mapStore.setLatitude(lat);
    mapStore.setLongitude(lon);
    mapStore.setAddress(location.value);
    mapStore.setVisible();

    const payload = {
      location: location.value,
      latitude: lat,
      longitude: lon,
      area: area.value,
      numberOfRooms: rooms.value,
      floor: floor.value,
      maxFloor: max_floor.value,
      year: year.value,
      rent: rent.value,
      marketType: market.value,
      condition: condition.value,
      heating: heating.value,
      buildingType: type.value,

      equipment: {
        "lodówka_bool": equipment.value.includes("Fridge"),
        "klimatyzacja_bool": equipment.value.includes("Air Conditioning"),
        "winda_bool": equipment.value.includes("Lift"),
        "kuchenka_bool": equipment.value.includes("Stove"),
        "pralka_bool": equipment.value.includes("Washing Machine"),
        "zmywarka_bool": equipment.value.includes("Dishwasher"),
        "telewizor_bool": equipment.value.includes("TV"),
        "meble_bool": equipment.value.includes("Furnished"),
        "piekarnik_bool": equipment.value.includes("Oven")
      },

      safety: {
        "domofon / wideofon_bool": safety.value.includes("Intercom"),
        "rolety antywłamaniowe_bool": safety.value.includes("Security roller shutters"),
        "monitoring / ochrona_bool": safety.value.includes("Security/CCTV"),
        "system alarmowy_bool": safety.value.includes("Alarm"),
        "drzwi / okna antywłamaniowe_bool": safety.value.includes("Burglar-proof doors/windows"),
        "teren zamknięty_bool": safety.value.includes("Gated Community")
      },

      media: {
        "telewizja kablowa_bool": media.value.includes("TV"),
        "internet_bool": media.value.includes("Internet")
      },

      additionalSpace: {
        "garaż/miejsce parkingowe_bool": space.value.includes("Parking"),
        "ogródek_bool": space.value.includes("Garden"),
        "taras_bool": space.value.includes("Terrace"),
        "balkon_bool": space.value.includes("Balcony"),
        "pom. użytkowe_bool": space.value.includes("Storage Room"),
        "piwnica_bool": space.value.includes("Basement")
      }
    };

    const authToken = authStore.getToken;
    
    let response_price;
    if (!authToken) {
      response_price = await axios.post('/api/search', payload);
    } else {
      response_price = await axios.post('/api/search', payload, {
        headers: {
          Authorization: `Bearer ${authToken}`
        }
      });
    }

    const price = response_price.data.price;


    const barPlot = response_price.data.barPlot;
    const waterfallPlot = response_price.data.waterfallPlot;
    mapStore.setBarPlot(barPlot);
    mapStore.setWaterfallPlot(waterfallPlot);
    mapStore.setPrice(price);
    mapStore.showPrice();
    
  } catch (error) {
    console.error('Form submission error:', error);
    
    mapStore.setLoading(false);
    mapStore.isPriceVisible = false;
    
    if (error instanceof yup.ValidationError) {
      modalError.value = error.message;
      isModalOpen.value = true;
    }
    else if (axios.isAxiosError(error)) {
      if (error.response?.status === 404) {
        modalError.value = "No results found for the provided address.";
      } else {
        modalError.value = error.response?.data?.message || error.message;
      }
      isModalOpen.value = true;
    } else {
      modalError.value = error.message || 'An unexpected error occurred';
      isModalOpen.value = true;
    }
  } finally {
    mapStore.setLoading(false);
  }

};
</script>
