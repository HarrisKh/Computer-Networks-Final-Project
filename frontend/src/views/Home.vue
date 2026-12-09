<script setup>
import { auth } from '../auth'
</script>

<template>
  <div class="card">
    <h2>Welcome, {{ auth.user.username }}</h2>
    <p>Your role: <strong>{{ auth.user.role }}</strong></p>
    <p>Use the menu to submit a complaint or view your existing ones.</p>
  </div>
</template>