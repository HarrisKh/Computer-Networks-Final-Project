<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'
import { auth } from '../auth'

const complaints = ref([])
const loading = ref(true)
const error = ref('')
const statusMessage = ref('')

// Track per-complaint status selection for admin updates
const statusDrafts = ref({})

// Inline edit state
const editingId = ref(null)
const editForm = ref({ title: '', category: '', phone: '', description: '' })

const categories = ['IT / Wi-Fi', 'Hostel', 'Classroom', 'Transport', 'Academics', 'Other']
const statuses = ['pending', 'in_progress', 'resolved', 'rejected']

async function fetchComplaints() {
  loading.value = true
  error.value = ''
  const res = await api('/complaints')
  loading.value = false

  if (!res.ok) {
    error.value = res.error
    return
  }

  complaints.value = res.body || []
  const drafts = {}
  for (const c of complaints.value) {
    drafts[c.id] = c.status
  }
  statusDrafts.value = drafts
}

function startEdit(c) {
  editingId.value = c.id
  editForm.value = {
    title: c.title,
    category: c.category,
    phone: c.phone,
    description: c.description,
  }
  error.value = ''
  statusMessage.value = ''
}

function cancelEdit() {
  editingId.value = null
}

async function saveEdit(id) {
  error.value = ''
  statusMessage.value = ''
  const { title, category, phone, description } = editForm.value
  if (!title || !category || !phone || !description) {
    error.value = 'All fields are required when editing.'
    return
  }

  const res = await api(`/complaints/${id}`, 'PUT', { title, category, phone, description })
  if (!res.ok) {
    error.value = res.error
    return
  }

  const idx = complaints.value.findIndex((c) => c.id === id)
  if (idx !== -1) complaints.value[idx] = res.body
  editingId.value = null
  statusMessage.value = `Complaint #${id} updated.`
}

async function updateStatus(id) {
  error.value = ''
  statusMessage.value = ''
  const res = await api(`/complaints/${id}/status`, 'PATCH', {
    status: statusDrafts.value[id],
  })

  if (!res.ok) {
    error.value = res.error
    return
  }

  const idx = complaints.value.findIndex((c) => c.id === id)
  if (idx !== -1) complaints.value[idx] = res.body
  statusMessage.value = `Complaint #${id} status updated to "${res.body.status}".`
}

async function removeComplaint(id) {
  error.value = ''
  statusMessage.value = ''
  const res = await api(`/complaints/${id}`, 'DELETE')

  if (!res.ok) {
    error.value = res.error
    return
  }

  complaints.value = complaints.value.filter((c) => c.id !== id)
  statusMessage.value = `Complaint #${id} deleted.`
}

onMounted(fetchComplaints)
</script>

<template>
  <div class="card">
    <div class="header-row">
      <h2>{{ auth.user?.role === 'admin' ? 'All Complaints (Admin)' : 'My Complaints' }}</h2>
      <router-link class="new-link" to="/complaints/new">+ New Complaint</router-link>
    </div>

    <p v-if="loading">Loading complaints...</p>
    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="statusMessage" class="success">{{ statusMessage }}</p>

    <p v-if="!loading && complaints.length === 0" class="empty">
      No complaints found. Click "+ New Complaint" to submit one.
    </p>

    <div v-for="c in complaints" :key="c.id" class="complaint-item">
      <!-- Edit Mode -->
      <template v-if="editingId === c.id">
        <label>Title</label>
        <input v-model.trim="editForm.title" type="text" />

        <label>Category</label>
        <select v-model="editForm.category">
          <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
        </select>

        <label>Phone</label>
        <input v-model.trim="editForm.phone" type="tel" />

        <label>Description</label>
        <textarea v-model.trim="editForm.description" rows="3" />

        <div class="actions">
          <button @click="saveEdit(c.id)">Save</button>
          <button class="secondary" @click="cancelEdit">Cancel</button>
        </div>
      </template>

      <!-- View Mode -->
      <template v-else>
        <div class="item-top">
          <div>
            <strong>#{{ c.id }} — {{ c.title }}</strong>
            <span class="meta">{{ c.category }} · Phone: {{ c.phone }}</span>
          </div>
          <span class="badge" :class="c.status">{{ c.status }}</span>
        </div>

        <p class="desc">{{ c.description }}</p>
        <p v-if="auth.user?.role === 'admin'" class="meta">Submitted by User ID: {{ c.owner_id }}</p>

        <!-- Admin-only status update controls -->
        <div v-if="auth.user?.role === 'admin'" class="admin-bar">
          <select v-model="statusDrafts[c.id]">
            <option v-for="st in statuses" :key="st" :value="st">{{ st }}</option>
          </select>
          <button @click="updateStatus(c.id)">Update Status</button>
        </div>

        <div v-if="auth.user?.role === 'admin' || c.owner_id === auth.user?.id" class="actions">
          <button class="secondary" @click="startEdit(c)">Edit</button>
          <button class="danger" @click="removeComplaint(c.id)">Delete</button>
        </div>
      </template>
    </div>
  </div>
</template>

<style scoped>
.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.header-row h2 {
  margin: 0;
}

.new-link {
  color: #2f6fed;
  font-weight: 600;
  text-decoration: none;
}

.empty {
  color: #666;
}

.complaint-item {
  border: 1px solid #e0e0e0;
  border-radius: 6px;
  padding: 16px;
  margin-top: 14px;
  background: #fafafa;
}

.item-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}

.meta {
  display: block;
  font-size: 0.85rem;
  color: #555;
  margin-top: 4px;
}

.desc {
  margin: 10px 0;
  white-space: pre-wrap;
}

.badge {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  background: #e2e8f0;
  color: #1e293b;
}

.badge.pending {
  background: #fef3c7;
  color: #92400e;
}

.badge.in_progress {
  background: #dbeafe;
  color: #1e40af;
}

.badge.resolved {
  background: #dcfce7;
  color: #166534;
}

.badge.rejected {
  background: #fee2e2;
  color: #991b1b;
}

.admin-bar {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-top: 10px;
}

.admin-bar select {
  width: auto;
  margin-top: 0;
}

.admin-bar button {
  margin-top: 0;
}

.actions {
  display: flex;
  gap: 8px;
  margin-top: 10px;
}

.actions button {
  margin-top: 0;
}

button.secondary {
  background: #64748b;
}

button.danger {
  background: #dc2626;
}
</style>
