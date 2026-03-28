<template>
  <div class="reputation-history">
    <h3>Reputation History</h3>
    <div v-if="loading" class="loading">Loading history...</div>
    <div v-else-if="entries.length" class="history-list">
      <div v-for="entry in entries" :key="entry.id" class="history-item">
        <span class="rep-amount" :class="{ positive: entry.amount > 0, negative: entry.amount < 0 }">
          {{ entry.amount > 0 ? '+' : '' }}{{ entry.amount }}
        </span>
        <div class="rep-details">
          <span class="rep-type">{{ formatType(entry.reputation_type) }}</span>
          <span class="rep-desc">{{ entry.description }}</span>
        </div>
        <span class="rep-time">{{ formatTime(entry.created_at) }}</span>
      </div>
    </div>
    <div v-else class="empty-state">No reputation history yet.</div>

    <button
      v-if="hasMore"
      class="btn-secondary load-more"
      @click="loadMore"
    >
      Load More
    </button>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '../../api/axiosConfig'
import { formatRelativeTime } from '../../utils/formatters'

export default {
  name: 'ReputationHistory',
  props: {
    username: { type: String, required: true },
  },
  setup(props) {
    const entries = ref([])
    const loading = ref(false)
    const page = ref(1)
    const hasMore = ref(false)

    const typeLabels = {
      upvote_received: 'Upvote Received',
      downvote_received: 'Downvote Received',
      post_created: 'Post Created',
      thread_created: 'Thread Created',
      best_answer: 'Best Answer',
      badge_awarded: 'Badge Awarded',
      manual_adjustment: 'Manual Adjustment',
    }

    const fetchHistory = async () => {
      loading.value = true
      try {
        const res = await api.get(`/reputation/history/${props.username}/`, {
          params: { page: page.value, page_size: 20 },
        })
        const data = res.data
        if (page.value === 1) {
          entries.value = data.results || []
        } else {
          entries.value.push(...(data.results || []))
        }
        hasMore.value = entries.value.length < (data.total || 0)
      } catch {
        entries.value = page.value === 1 ? [] : entries.value
      } finally {
        loading.value = false
      }
    }

    const loadMore = () => {
      page.value++
      fetchHistory()
    }

    const formatType = (type) => typeLabels[type] || type

    onMounted(fetchHistory)

    return {
      entries,
      loading,
      hasMore,
      loadMore,
      formatType,
      formatTime: formatRelativeTime,
    }
  },
}
</script>

<style scoped>
h3 {
  margin-bottom: 16px;
  font-size: 18px;
}

.history-list {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}

.history-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 12px 16px;
  border-bottom: 1px solid var(--bg-tertiary);
  background: var(--bg-primary);
}
.history-item:last-child {
  border-bottom: none;
}

.rep-amount {
  font-size: 16px;
  font-weight: 700;
  min-width: 50px;
  text-align: right;
}
.rep-amount.positive { color: var(--success); }
.rep-amount.negative { color: var(--danger); }

.rep-details {
  flex: 1;
}

.rep-type {
  display: block;
  font-size: 14px;
  font-weight: 500;
}

.rep-desc {
  font-size: 13px;
  color: var(--text-muted);
}

.rep-time {
  font-size: 12px;
  color: var(--text-muted);
  white-space: nowrap;
}

.load-more {
  display: block;
  margin: 16px auto;
}

.loading,
.empty-state {
  text-align: center;
  padding: 30px;
  color: var(--text-muted);
}
</style>
