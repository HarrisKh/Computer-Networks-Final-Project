<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'

const router = useRouter()
const email = ref('')
const username = ref('')
const password = ref('')
const error = ref('')

async function submit() {
  error.value = ''
  const res = await api('/auth/register', 'POST', {
    email: email.value,
    username: username.value,
    password: password.value,
  })
  if (!res.ok) {
    error.value = res.error
    return
  }
  router.push('/login')
}
</script>

<template>
  <div class="card">
    <h2>Register</h2>
    <label>Email</label>
    <input v-model="email" type="email" />
    <label>Username</label>
    <input v-model="username" type="text" />
    <label>Password</label>
    <input v-model="password" type="password" @keyup.enter="submit" />
    <button @click="submit">Create account</button>
    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>