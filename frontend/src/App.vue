<script setup>
import { useRouter } from 'vue-router'
import { auth, logout } from './auth'

const router = useRouter()

async function handleLogout() {
  await logout()
  router.push('/login')
}
</script>

<template>
  <nav class="navbar">
    <strong>Student Complaint Portal</strong>
    <div class="links">
      <template v-if="auth.user">
        <router-link to="/">Home</router-link>
        <router-link to="/complaints/new">New complaint</router-link>
        <router-link to="/complaints">My complaints</router-link>
        <router-link to="/change-password">Change password</router-link>
        <span class="who">{{ auth.user.username }} ({{ auth.user.role }})</span>
        <button @click="handleLogout">Logout</button>
      </template>
      <template v-else>
        <router-link to="/login">Login</router-link>
        <router-link to="/register">Register</router-link>
      </template>
    </div>
  </nav>
  <main class="page">
    <router-view />
  </main>
</template>