import { reactive } from 'vue'
import { api } from './api'

export const auth = reactive({ user: null, loaded: false })

export async function loadUser() {
  const res = await api('/auth/me')
  auth.user = res.ok ? res.body.data : null
  auth.loaded = true
}

export async function logout() {
  await api('/auth/logout', 'POST')
  auth.user = null
}