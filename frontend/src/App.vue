<script>
import { RouterLink, RouterView } from 'vue-router'
import { notificationStore } from './notificationStore';

export default {
  async created() {
    const store = notificationStore();
    const response = await fetch(
      `http://localhost:5000/api/feedback/list`,
      {method: "GET"}
    )
    const data = await response.json();
    store.setPending(data);
  }
};
</script>

<template>
  <RouterView />
</template>

<style scoped>
</style>
