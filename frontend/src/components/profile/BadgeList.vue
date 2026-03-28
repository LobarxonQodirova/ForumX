<template>
  <div class="badge-list">
    <h3>Badges</h3>
    <div v-if="loading" class="loading">Loading badges...</div>
    <div v-else-if="badges.length" class="badges-grid">
      <div v-for="ub in badges" :key="ub.id" class="badge-card" :class="ub.badge.tier">
        <div class="badge-icon">{{ ub.badge.icon || '&#127942;' }}</div>
        <div class="badge-info">
          <span class="badge-name">{{ ub.badge.name }}</span>
          <span class="badge-tier">{{ ub.badge.tier }}</span>
          <p class="badge-desc">{{ ub.badge.description }}</p>
          <span class="badge-date">Earned {{ formatTime(ub.awarded_at) }}</span>
        </div>
      </div>
    </div>
    <div v-else class="empty-state">No badges earned yet.</div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../../api/axiosConfig'
import { formatRelativeTime } from '../../utils/formatters'

export default {
  name: 'BadgeList',
  props: {
    username: { type: String, required: true },
  },
  setup(props) {
    const badges = ref([])
    const loading = ref(false)

    onMounted(async () => {
      loading.value = true
      try {
        const res = await api.get(`/reputation/badges/${props.username}/`)
        badges.value = res.data || []
      } catch {
        badges.value = []
      } finally {
        loading.value = false
      }
    })

    return { badges, loading, formatTime: formatRelativeTime }
  },
}
</script>

<style scoped>
h3 {
  margin-bottom: 16px;
  font-size: 18px;
}

.badges-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 12px;
}

.badge-card {
  display: flex;
  gap: 12px;
  padding: 14px;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  border-left: 4px solid var(--border);
}
.badge-card.bronze { border-left-color: #cd7f32; }
.badge-card.silver { border-left-color: #c0c0c0; }
.badge-card.gold { border-left-color: #ffd700; }
.badge-card.platinum { border-left-color: #e5e4e2; }

.badge-icon {
  font-size: 28px;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-tertiary);
  border-radius: 10px;
  flex-shrink: 0;
}

.badge-name {
  font-weight: 600;
  font-size: 14px;
}

.badge-tier {
  font-size: 11px;
  text-transform: uppercase;
  color: var(--text-muted);
  margin-left: 6px;
}

.badge-desc {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.badge-date {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 4px;
  display: block;
}

.loading,
.empty-state {
  text-align: center;
  padding: 30px;
  color: var(--text-muted);
}
</style>
