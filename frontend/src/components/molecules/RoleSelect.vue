<script setup>
import { ref, watch } from 'vue';
const props = defineProps({
  selected: String
});
const emit = defineEmits(['change']);
const role = ref(props.selected);

watch(role, (newVal) => emit('change', newVal));
</script>

<template>
  <select v-model="role" class="border rounded px-2 py-1 text-sm">
    <option value="USER">USER</option>
    <option value="ADMIN">ADMIN</option>
  </select>
</template>
