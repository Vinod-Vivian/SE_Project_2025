<script>
import { RouterLink, RouterView } from 'vue-router'
import { notificationStore } from './notificationStore';

export default {
  async created() {
    const token = localStorage.getItem("authToken");
    const store = notificationStore();
    const response = await fetch(
      `http://localhost:5000/api/feedback/list`,
      {
        method: "GET",
        headers: {
          "Authorization": `Bearer ${token}`,
          "Content-Type": "application/json"
        }
      }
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
