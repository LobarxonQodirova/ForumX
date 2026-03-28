<template>
  <div class="mod-queue">
    <div class="queue-header">
      <h2>Moderation Queue</h2>
      <div class="queue-filters">
        <select v-model="statusFilter" @change="fetchQueue">
          <option value="open">Open</option>
          <option value="in_review">In Review</option>
          <option value="resolved">Resolved</option>
          <option value="dismissed">Dismissed</option>
        </select>
        <select v-model="priorityFilter" @change="fetchQueue">
          <option value="">All Priorities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
      </div>
    </div>

    <div class="queue-stats">
      <div class="stat-card">
        <span class="stat-num">{{ stats.open || 0 }}</span>
        <span class="stat-label">Open</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">{{ stats.in_review || 0 }}</span>
        <span class="stat-label">In Review</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">{{ stats.resolved_today || 0 }}</span>
        <span class="stat-label">Resolved Today</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">{{ stats.total_bans_active || 0 }}</span>
        <span class="stat-label">Active Bans</span>
      </div>
    </div>

    <div v-if="loading" class="loading">Loading reports...</div>

    <div v-else class="queue-items">
      <div v-for="report in reports" :key="report.id" class="report-card card">
        <div class="report-header">
          <span class="report-id">#{{ report.id }}</span>
          <span class="priority-badge" :class="report.priority">
            {{ report.priority }}
          </span>
          <span class="report-count">{{ report.report_count }} report(s)</span>
          <span class="report-time">{{ report.created_at }}</span>
        </div>
        <div class="report-target">
          <p v-if="report.reported_post">
            Post by <strong>{{ report.reported_username }}</strong>
          </p>
          <p v-else-if="report.reported_thread">
            Thread by <strong>{{ report.reported_username }}</strong>
          </p>
        </div>
        <div v-if="report.assigned_to_username" class="report-assigned">
          Assigned to: {{ report.assigned_to_username }}
        </div>
        <div class="report-actions">
          <button class="btn-primary" @click="takeAction(report.id, 'resolve')">
            Resolve
          </button>
          <button class="btn-secondary" @click="takeAction(report.id, 'dismiss')">
            Dismiss
          </button>
          <button class="btn-secondary" @click="takeAction(report.id, 'escalate')">
            Escalate
          </button>
        </div>
      </div>
    </div>

    <div v-if="!loading && !reports.length" class="empty-state">
      No reports in this queue.
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { postApi } from '../../api/postApi'

export default {
  name: 'ModQueue',
  setup() {
    const reports = ref([])
    const stats = ref({})
    const loading = ref(false)
    const statusFilter = ref('open')
    const priorityFilter = ref('')

    const fetchQueue = async () => {
      loading.value = true
      try {
        const params = { status: statusFilter.value }
        if (priorityFilter.value) params.priority = priorityFilter.value
        const res = await postApi.getModerationQueue(params)
        reports.value = res.data.results || res.data || []
      } catch {
        reports.value = []
      } finally {
        loading.value = false
      }
    }

    const fetchStats = async () => {
      try {
        const res = await postApi.getModerationQueue({ action: 'stats' })
        stats.value = res.data || {}
      } catch {
        stats.value = {}
      }
    }

    const takeAction = async (reportId, action) => {
      try {
        await postApi.takeReportAction(reportId, {
          action,
          resolution: action === 'dismiss' ? 'Dismissed by moderator' : '',
        })
        await fetchQueue()
        await fetchStats()
      } catch (err) {
        console.error('Action failed:', err)
      }
    }

    onMounted(() => {
      fetchQueue()
      fetchStats()
    })

    return {
      reports,
      stats,
      loading,
      statusFilter,
      priorityFilter,
      fetchQueue,
      takeAction,
    }
  },
}
</script>

<style scoped>
.queue-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.queue-header h2 {
  font-size: 20px;
}

.queue-filters {
  display: flex;
  gap: 8px;
}

.queue-filters select {
  padding: 6px 10px;
  border: 1px solid var(--border);
  border-radius: 6px;
  font-size: 13px;
}

.queue-stats {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.stat-card {
  flex: 1;
  text-align: center;
  padding: 12px;
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: var(--radius);
}

.stat-num {
  display: block;
  font-size: 24px;
  font-weight: 700;
  color: var(--primary);
}

.stat-label {
  font-size: 12px;
  color: var(--text-muted);
}

.report-card {
  padding: 16px;
  margin-bottom: 8px;
}

.report-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
  font-size: 13px;
}

.report-id {
  font-weight: 600;
}

.priority-badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
}
.priority-badge.critical { background: #fee2e2; color: #991b1b; }
.priority-badge.high { background: #fff7ed; color: #9a3412; }
.priority-badge.medium { background: #fef3c7; color: #92400e; }
.priority-badge.low { background: #dbeafe; color: #1e40af; }

.report-count {
  color: var(--text-muted);
}

.report-time {
  margin-left: auto;
  color: var(--text-muted);
}

.report-target {
  font-size: 14px;
  margin-bottom: 8px;
}

.report-assigned {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.report-actions {
  display: flex;
  gap: 8px;
}

.loading,
.empty-state {
  text-align: center;
  padding: 40px;
  color: var(--text-muted);
}
</style>
