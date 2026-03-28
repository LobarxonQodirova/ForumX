<template>
  <div class="thread-list">
    <div class="thread-list-header">
      <h2 v-if="title">{{ title }}</h2>
      <div class="sort-controls">
        <select v-model="ordering" @change="$emit('sort', ordering)">
          <option value="-created_at">Newest</option>
          <option value="-score">Top Rated</option>
          <option value="-reply_count">Most Replies</option>
          <option value="-view_count">Most Viewed</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="loading-spinner">Loading threads...</div>

    <div v-else-if="threads.length" class="thread-items">
      <div
        v-for="thread in threads"
        :key="thread.id"
        class="thread-item card"
        :class="{ pinned: thread.is_pinned, featured: thread.is_featured }"
      >
        <div class="thread-votes">
          <span class="vote-score" :class="{ positive: thread.score > 0, negative: thread.score < 0 }">
            {{ thread.score }}
          </span>
          <span class="vote-label">votes</span>
        </div>

        <div class="thread-content">
          <div class="thread-badges">
            <span v-if="thread.is_pinned" class="badge badge-pinned">Pinned</span>
            <span v-if="thread.is_featured" class="badge badge-featured">Featured</span>
            <span v-if="thread.status === 'closed'" class="badge badge-closed">Closed</span>
            <span v-if="thread.has_poll" class="badge badge-poll">Poll</span>
          </div>

          <router-link :to="`/threads/${thread.slug}`" class="thread-title">
            {{ thread.title }}
          </router-link>

          <div class="thread-tags">
            <router-link
              v-for="tag in thread.tags"
              :key="tag.id"
              :to="{ name: 'Home', query: { tag: tag.slug } }"
              class="tag-chip"
              :style="{ borderColor: tag.color }"
            >
              {{ tag.name }}
            </router-link>
          </div>

          <div class="thread-meta">
            <router-link :to="`/profile/${thread.author_username}`" class="author">
              {{ thread.author_username }}
            </router-link>
            <span class="meta-sep">in</span>
            <router-link :to="`/forums/${thread.forum_slug}`" class="forum-name">
              {{ thread.forum_name }}
            </router-link>
            <span class="meta-sep">&middot;</span>
            <span class="time">{{ formatTime(thread.created_at) }}</span>
          </div>
        </div>

        <div class="thread-stats">
          <div class="stat">
            <span class="stat-val">{{ thread.reply_count }}</span>
            <span class="stat-lbl">replies</span>
          </div>
          <div class="stat">
            <span class="stat-val">{{ formatCount(thread.view_count) }}</span>
            <span class="stat-lbl">views</span>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="empty-state">
      <p>No threads found.</p>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { formatRelativeTime, formatNumber } from '../../utils/formatters'

export default {
  name: 'ThreadList',
  props: {
    threads: { type: Array, default: () => [] },
    title: { type: String, default: '' },
    loading: { type: Boolean, default: false },
  },
  emits: ['sort'],
  setup() {
    const ordering = ref('-created_at')
    return { ordering }
  },
  methods: {
    formatTime(date) {
      return formatRelativeTime(date)
    },
    formatCount(n) {
      return formatNumber(n)
    },
  },
}
</script>

<style scoped>
.thread-list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.thread-list-header h2 {
  font-size: 20px;
}

.sort-controls select {
  padding: 6px 10px;
  border: 1px solid var(--border);
  border-radius: 6px;
  font-size: 13px;
  background: var(--bg-primary);
}

.thread-item {
  display: flex;
  align-items: flex-start;
  padding: 14px 16px;
  gap: 14px;
  margin-bottom: 2px;
}
.thread-item.pinned {
  border-left: 3px solid var(--warning);
}
.thread-item.featured {
  border-left: 3px solid var(--primary);
}

.thread-votes {
  text-align: center;
  min-width: 50px;
}

.vote-score {
  display: block;
  font-size: 18px;
  font-weight: 700;
}
.vote-score.positive { color: var(--success); }
.vote-score.negative { color: var(--danger); }

.vote-label {
  font-size: 11px;
  color: var(--text-muted);
}

.thread-content {
  flex: 1;
  min-width: 0;
}

.thread-badges {
  display: flex;
  gap: 4px;
  margin-bottom: 4px;
}

.badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 600;
  text-transform: uppercase;
}
.badge-pinned { background: #fef3c7; color: #92400e; }
.badge-featured { background: #dbeafe; color: #1e40af; }
.badge-closed { background: #fee2e2; color: #991b1b; }
.badge-poll { background: #d1fae5; color: #065f46; }

.thread-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
}
.thread-title:hover {
  color: var(--primary);
}

.thread-tags {
  display: flex;
  gap: 4px;
  margin-top: 6px;
  flex-wrap: wrap;
}

.tag-chip {
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 11px;
  border: 1px solid var(--border);
  color: var(--text-secondary);
  background: var(--bg-tertiary);
}

.thread-meta {
  margin-top: 6px;
  font-size: 13px;
  color: var(--text-muted);
}

.author {
  color: var(--primary);
  font-weight: 500;
}

.forum-name {
  color: var(--text-secondary);
}

.meta-sep {
  margin: 0 4px;
}

.thread-stats {
  display: flex;
  gap: 16px;
  text-align: center;
  flex-shrink: 0;
}

.stat-val {
  display: block;
  font-weight: 600;
  font-size: 14px;
}

.stat-lbl {
  font-size: 11px;
  color: var(--text-muted);
}

.loading-spinner,
.empty-state {
  text-align: center;
  padding: 40px;
  color: var(--text-muted);
}

@media (max-width: 768px) {
  .thread-votes,
  .thread-stats {
    display: none;
  }
}
</style>
