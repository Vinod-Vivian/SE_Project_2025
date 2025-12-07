import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import DashboardView from '@/views/DashboardView.vue'
import FeedbackView from '@/views/FeedbackView.vue'
import AIResponsesView from '@/views/AIResponsesView.vue'
import DateRangeView from '@/views/DateRangeView.vue'
import ActionCentreView from '@/views/ActionCentreView.vue'
import DashboardView2 from '@/views/DashboardView2.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'login', component: LoginView },
    { path: '/dashboard', name: 'dashboard', component: DashboardView },
    { path: '/dashboard2', name: 'dashboard2', component: DashboardView2 },
    { path: '/feedback', name: 'feedback', component: FeedbackView },
    { path: '/airesponses', name: 'airesponses', component: AIResponsesView },
    { path: '/daterange', name: 'daterange', component: DateRangeView },
    { path: '/actioncentre', name: 'actioncentre', component: ActionCentreView },
  ],
})

// Role-based route protection
const adminOnlyRoutes = ['dashboard', 'feedback', 'airesponses', 'daterange', 'actioncentre'];
const analystOnlyRoutes = ['dashboard2'];

router.beforeEach((to, from, next) => {
  const publicPages = ['login'];
  const authRequired = !publicPages.includes(to.name);
  const token = localStorage.getItem('authToken');
  const role = localStorage.getItem('userRole');

  // Public pages (login) - always accessible
  if (publicPages.includes(to.name)) {
    return next();
  }

  // Protected routes - require authentication
  if (authRequired && !token) {
    return next({ name: 'login' });
  }

  // Admin-only routes
  if (adminOnlyRoutes.includes(to.name)) {
    if (role !== 'admin') {
      // Redirect analysts to their dashboard, others to login
      if (role === 'analyst') {
        return next({ name: 'dashboard2' });
      }
      return next({ name: 'login' });
    }
  }

  // Analyst-only routes
  if (analystOnlyRoutes.includes(to.name)) {
    if (role !== 'analyst') {
      // Redirect admins to their dashboard, others to login
      if (role === 'admin') {
        return next({ name: 'dashboard' });
      }
      return next({ name: 'login' });
    }
  }

  // All checks passed
  return next();
});

export default router
