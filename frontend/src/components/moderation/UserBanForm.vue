<template>
  <div class="ban-form card">
    <h3>Ban User</h3>
    <form @submit.prevent="submitBan">
      <div class="form-group">
        <label for="ban-username">Username</label>
        <input
          id="ban-username"
          v-model="form.username"
          type="text"
          placeholder="Enter username"
          required
        />
      </div>

      <div class="form-group">
        <label for="ban-type">Ban Type</label>
        <select id="ban-type" v-model="form.ban_type" required>
          <option value="temporary">Temporary</option>
          <option value="permanent">Permanent</option>
        </select>
      </div>

      <div v-if="form.ban_type === 'temporary'" class="form-group">
        <label for="ban-duration">Duration (hours)</label>
        <input
          id="ban-duration"
          v-model.number="form.duration_hours"
          type="number"
          min="1"
          max="8760"
          placeholder="e.g., 24"
          required
        />
        <span class="hint">
          {{ form.duration_hours ? formatDuration(form.duration_hours) : '' }}
        </span>
      </div>

      <div class="form-group">
        <label for="ban-reason">Reason</label>
        <textarea
          id="ban-reason"
          v-model="form.reason"
          placeholder="Explain the reason for this ban..."
          rows="3"
          required
        ></textarea>
      </div>

      <div class="form-actions">
        <button type="button" class="btn-secondary" @click="$emit('cancel')">
          Cancel
        </button>
        <button type="submit" class="btn-danger" :disabled="submitting">
          {{ submitting ? 'Banning...' : 'Ban User' }}
        </button>
      </div>

      <div v-if="error" class="error-message">{{ error }}</div>
      <div v-if="success" class="success-message">{{ success }}</div>
    </form>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { postApi } from '../../api/postApi'

export default {
  name: 'UserBanForm',
  props: {
    prefillUsername: { type: String, default: '' },
  },
  emits: ['cancel', 'banned'],
  setup(props, { emit }) {
    const form = reactive({
      username: props.prefillUsername,
      ban_type: 'temporary',
      duration_hours: 24,
      reason: '',
    })
    const submitting = ref(false)
    const error = ref('')
    const success = ref('')

    const formatDuration = (hours) => {
      if (hours < 24) return `${hours} hour(s)`
      const days = Math.floor(hours / 24)
      const rem = hours % 24
      return `${days} day(s)${rem ? ` ${rem} hour(s)` : ''}`
    }

    const submitBan = async () => {
      submitting.value = true
      error.value = ''
      success.value = ''

      try {
        await postApi.banUser(form)
        success.value = `${form.username} has been banned.`
        emit('banned', form.username)
      } catch (err) {
        error.value =
          err.response?.data?.detail ||
          Object.values(err.response?.data || {}).flat().join(' ') ||
          'Failed to ban user.'
      } finally {
        submitting.value = false
      }
    }

    return { form, submitting, error, success, formatDuration, submitBan }
  },
}
</script>

<style scoped>
.ban-form {
  padding: 20px;
  max-width: 500px;
}

h3 {
  margin-bottom: 16px;
  color: var(--danger);
}

.form-group {
  margin-bottom: 14px;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 6px;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  font-size: 14px;
  font-family: inherit;
}

.hint {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
  display: block;
}

.form-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  margin-top: 16px;
}

.error-message {
  margin-top: 12px;
  padding: 8px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius);
  color: var(--danger);
  font-size: 13px;
}

.success-message {
  margin-top: 12px;
  padding: 8px;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  border-radius: var(--radius);
  color: var(--success);
  font-size: 13px;
}
</style>
