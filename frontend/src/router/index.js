import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import DashboardView from '@/views/DashboardView.vue'
import FeedbackView from '@/views/FeedbackView.vue'
import AIResponsesView from '@/views/AIResponsesView.vue'
import DateRangeView from '@/views/DateRangeView.vue'
import ActionCentreView from '@/views/ActionCentreView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {path: '/',name: 'login',component: LoginView},
    {path: '/dashboard',name: 'dashboard',component: DashboardView},
    {path: '/feedback',name: 'feedback',component: FeedbackView},
    {path: '/airesponses', name: 'airesponses', component: AIResponsesView},
    {path: '/daterange', name: 'daterange', component: DateRangeView},
    {path: '/actioncentre', name: 'actioncentre', component: ActionCentreView},
  ],
})

router.beforeEach((to, from, next) => {
  const publicPages = ['login'];
  const authRequired = !publicPages.includes(to.name);
  const token = localStorage.getItem('authToken');
  const role = localStorage.getItem('userRole');

  if (authRequired) {
    if (!token) {
      return next({ name: 'login' });
    }
    if (role !== 'admin') {
      return next({ name: 'login' });
    }
  }
  return next();
});


export default router
