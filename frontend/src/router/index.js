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

export default router
