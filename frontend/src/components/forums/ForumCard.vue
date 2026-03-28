<template>
  <router-link :to="`/forums/${forum.slug}`" class="forum-card card">
    <div class="forum-icon">
      {{ forum.icon || '&#128172;' }}
    </div>
    <div class="forum-info">
      <h3 class="forum-name">{{ forum.name }}</h3>
      <p class="forum-description">{{ forum.description }}</p>
      <div v-if="forum.moderator_usernames && forum.moderator_usernames.length" class="forum-mods">
        <span class="mods-label">Mods:</span>
        <span v-for="mod in forum.moderator_usernames.slice(0, 3)" :key="mod" class="mod-name">
          {{ mod }}
        </span>
      </div>
    </div>
    <div class="forum-meta">
      <div class="meta-item">
        <span class="meta-value">{{ formatCount(forum.thread_count) }}</span>
        <span class="meta-label">Threads</span>
      </div>
      <div class="meta-item">
        <span class="meta-value">{{ formatCount(forum.post_count) }}</span>
        <span class="meta-label">Posts</span>
      </div>
    </div>
    <div class="forum-last-post">
      <template v-if="forum.last_post_at">
        <span class="last-post-time">{{ formatTime(forum.last_post_at) }}</span>
        <span class="last-post-by">by {{ forum.last_post_by_username }}</span>
      </template>
      <span v-else class="no-posts">No posts yet</span>
    </div>
  </router-link>
</template>

<script>
import { formatRelativeTime, formatNumber } from '../../utils/formatters'

export default {
  name: 'ForumCard',
  props: {
    forum: { type: Object, required: true },
  },
  methods: {
    formatTime(date) {
      return formatRelativeTime(date)
    },
    formatCount(num) {
      return formatNumber(num)
    },
  },
}
</script>

<style scoped>
.forum-card {
  display: flex;
  align-items: center;
  padding: 16px;
  gap: 16px;
  text-decoration: none;
  color: var(--text-primary);
  transition: background 0.15s;
}
.forum-card:hover {
  background: var(--bg-tertiary);
  text-decoration: none;
}

.forum-icon {
  font-size: 28px;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-tertiary);
  border-radius: 10px;
  flex-shrink: 0;
}

.forum-info {
  flex: 1;
  min-width: 0;
}

.forum-name {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 4px;
}

.forum-description {
  font-size: 13px;
  color: var(--text-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.forum-mods {
  display: flex;
  gap: 4px;
  margin-top: 4px;
  font-size: 11px;
  color: var(--text-muted);
}

.mod-name {
  background: var(--bg-tertiary);
  padding: 1px 6px;
  border-radius: 4px;
}

.forum-meta {
  display: flex;
  gap: 20px;
  text-align: center;
}

.meta-value {
  display: block;
  font-weight: 700;
  font-size: 16px;
  color: var(--text-primary);
}

.meta-label {
  font-size: 11px;
  color: var(--text-muted);
  text-transform: uppercase;
}

.forum-last-post {
  width: 140px;
  text-align: right;
  font-size: 12px;
  color: var(--text-muted);
  flex-shrink: 0;
}

.last-post-time {
  display: block;
}

.last-post-by {
  color: var(--primary);
}

.no-posts {
  font-style: italic;
}

@media (max-width: 768px) {
  .forum-meta,
  .forum-last-post {
    display: none;
  }
}
</style>
