<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { loadUser } from '../auth'

const router = useRouter()
const email = ref('')
const password = ref('')
const error = ref('')

async function submit() {
  error.value = ''
  const res = await api('/auth/login', 'POST', { email: email.value, password: password.value })
  if (!res.ok) {
    error.value = res.error
    return
  }
  await loadUser()
  router.push('/')
}
</script>

<template>
  <div class="card">
    <h2>Login</h2>
    <label>Email</label>
    <input v-model="email" type="email" />
    <label>Password</label>
    <input v-model="password" type="password" @keyup.enter="submit" />
    <button @click="submit">Login</button>
    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>