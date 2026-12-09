import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadUser } from './auth'
import Home from './views/Home.vue'
import Login from './views/Login.vue'
import Register from './views/Register.vue'
import ChangePassword from './views/ChangePassword.vue'
import NewComplaint from './views/NewComplaint.vue'
import ComplaintList from './views/ComplaintList.vue'

const routes = [
  { path: '/', component: Home, meta: { requiresAuth: true } },
  { path: '/login', component: Login, meta: { guestOnly: true } },
  { path: '/register', component: Register, meta: { guestOnly: true } },
  { path: '/change-password', component: ChangePassword, meta: { requiresAuth: true } },
  { path: '/complaints/new', component: NewComplaint, meta: { requiresAuth: true } },
  { path: '/complaints', component: ComplaintList, meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  if (!auth.loaded) {
    await loadUser()
  }
  if (to.meta.requiresAuth && !auth.user) {
    return '/login'
  }
  if (to.meta.guestOnly && auth.user) {
    return '/'
  }
})

export default router