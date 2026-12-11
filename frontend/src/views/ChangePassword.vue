<script setup>
import { ref } from 'vue'
import { api } from '../api'

const oldPassword = ref('')
const newPassword = ref('')
const error = ref('')
const message = ref('')

async function submit() {
  error.value = ''
  message.value = ''
  const res = await api('/auth/change-password', 'PUT', {
    old_password: oldPassword.value,
    new_password: newPassword.value,
  })
  if (!res.ok) {
    error.value = res.error
    return
  }
  message.value = 'Password changed successfully'
  oldPassword.value = ''
  newPassword.value = ''
}
</script>

<template>
  <div class="card">
    <h2>Change password</h2>
    <label>Old password</label>
    <input v-model="oldPassword" type="password" />
    <label>New password</label>
    <input v-model="newPassword" type="password" @keyup.enter="submit" />
    <button @click="submit">Change password</button>
    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="message" class="success">{{ message }}</p>
  </div>
</template>