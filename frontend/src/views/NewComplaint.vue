<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'

const router = useRouter()

const title = ref('')
const category = ref('IT / Wi-Fi')
const phone = ref('')
const description = ref('')
const error = ref('')
const submitting = ref(false)

const categories = ['IT / Wi-Fi', 'Hostel', 'Classroom', 'Transport', 'Academics', 'Other']

async function submit() {
  error.value = ''

  if (!title.value || !category.value || !phone.value || !description.value) {
    error.value = 'Please fill in all fields.'
    return
  }

  submitting.value = true
  const res = await api('/complaints', 'POST', {
    title: title.value,
    category: category.value,
    phone: phone.value,
    description: description.value,
  })
  submitting.value = false

  if (!res.ok) {
    error.value = res.error
    return
  }

  router.push('/complaints')
}
</script>

<template>
  <div class="card">
    <h2>Submit a Complaint</h2>
    <form @submit.prevent="submit">
      <label for="title">Title</label>
      <input
        id="title"
        v-model.trim="title"
        type="text"
        placeholder="Short summary of the issue"
      />

      <label for="category">Category</label>
      <select id="category" v-model="category">
        <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
      </select>

      <label for="phone">Contact Phone</label>
      <input
        id="phone"
        v-model.trim="phone"
        type="tel"
        placeholder="0300-1234567"
      />

      <label for="description">Description</label>
      <textarea
        id="description"
        v-model.trim="description"
        rows="4"
        placeholder="Describe your complaint in detail..."
      />

      <button type="submit" :disabled="submitting">
        {{ submitting ? 'Submitting...' : 'Submit Complaint' }}
      </button>
    </form>

    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>
