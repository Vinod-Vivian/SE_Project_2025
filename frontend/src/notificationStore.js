import { defineStore } from 'pinia';

export const notificationStore = defineStore('notifications', {
    state: () => ({
        pendingCount: 0
    }),

    actions: {
        setPending(items) {
            this.pendingCount = items.length;
        }
    }
});
