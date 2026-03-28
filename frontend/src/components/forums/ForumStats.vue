<template>
  <div class="forum-stats card">
    <h3 class="stats-title">Forum Statistics</h3>
    <div class="stats-grid">
      <div class="stat-box">
        <span class="stat-number">{{ formatCount(stats.total_threads) }}</span>
        <span class="stat-label">Threads</span>
      </div>
      <div class="stat-box">
        <span class="stat-number">{{ formatCount(stats.total_posts) }}</span>
        <span class="stat-label">Posts</span>
      </div>
      <div class="stat-box">
        <span class="stat-number">{{ stats.moderators ? stats.moderators.length : 0 }}</span>
        <span class="stat-label">Moderators</span>
      </div>
    </div>

    <div v-if="stats.moderators && stats.moderators.length" class="moderators-section">
      <h4>Moderators</h4>
      <div class="mod-list">
        <router-link
          v-for="mod in stats.moderators"
          :key="mod"
          :to="`/profile/${mod}`"
          class="mod-chip"
        >
          @{{ mod }}
        </router-link>
      </div>
    </div>

    <div v-if="stats.recent_threads && stats.recent_threads.length" class="recent-section">
      <h4>Recent Threads</h4>
      <ul class="recent-list">
        <li v-for="thread in stats.recent_threads" :key="thread.id" class="recent-item">
          <div class="recent-title">{{ thread.title }}</div>
          <div class="recent-meta">
            <span>by {{ thread.author }}</span>
            <span>{{ thread.reply_count }} replies</span>
          </div>
        </li>
      </ul>
    </div>
  </div>
</template>

<script>
import { formatNumber } from '../../utils/formatters'

export default {
  name: 'ForumStats',
  props: {
    stats: { type: Object, default: () => ({}) },
  },
  methods: {
    formatCount(n) {
      return formatNumber(n || 0)
    },
  },
}
</script>

<style scoped>
.forum-stats {
  padding: 20px;
}

.stats-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 16px;
}

.stats-grid {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}

.stat-box {
  flex: 1;
  text-align: center;
  padding: 12px;
  background: var(--bg-tertiary);
  border-radius: var(--radius);
}

.stat-number {
  display: block;
  font-size: 24px;
  font-weight: 700;
  color: var(--primary);
}

.stat-label {
  font-size: 12px;
  color: var(--text-muted);
  text-transform: uppercase;
}

.moderators-section,
.recent-section {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

h4 {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 8px;
}

.mod-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.mod-chip {
  padding: 4px 10px;
  background: var(--bg-tertiary);
  border-radius: 14px;
  font-size: 13px;
  color: var(--primary);
}

.recent-list {
  list-style: none;
}

.recent-item {
  padding: 8px 0;
  border-bottom: 1px solid var(--bg-tertiary);
}

.recent-title {
  font-size: 14px;
  font-weight: 500;
}

.recent-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 2px;
}
</style>
