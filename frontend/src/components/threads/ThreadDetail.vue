<template>
  <article v-if="thread" class="thread-detail card">
    <div class="thread-header">
      <div class="thread-badges">
        <span v-if="thread.is_pinned" class="badge badge-pinned">Pinned</span>
        <span v-if="thread.status === 'closed'" class="badge badge-closed">Closed</span>
      </div>
      <h1 class="thread-title">{{ thread.title }}</h1>
      <div class="thread-meta">
        <router-link :to="`/profile/${thread.author_username}`" class="author">
          <img
            v-if="thread.author_avatar"
            :src="thread.author_avatar"
            class="author-avatar"
            :alt="thread.author_username"
          />
          <span class="author-name">{{ thread.author_username }}</span>
          <span class="author-karma">{{ thread.author_karma }} karma</span>
        </router-link>
        <span class="post-time">{{ formatTime(thread.created_at) }}</span>
        <span class="view-count">{{ formatCount(thread.view_count) }} views</span>
      </div>
    </div>

    <div class="thread-tags" v-if="thread.tags && thread.tags.length">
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

    <div class="thread-body" v-html="thread.content_html || thread.content"></div>

    <ThreadPoll v-if="thread.poll" :poll="thread.poll" :thread-slug="thread.slug" />

    <div class="thread-actions">
      <div class="vote-actions">
        <button class="vote-btn upvote" title="Upvote">&#9650;</button>
        <span class="vote-score" :class="{ positive: thread.score > 0 }">{{ thread.score }}</span>
        <button class="vote-btn downvote" title="Downvote">&#9660;</button>
      </div>
      <div class="action-buttons">
        <button
          class="action-btn"
          :class="{ active: thread.is_subscribed }"
          @click="$emit('subscribe')"
        >
          {{ thread.is_subscribed ? 'Unsubscribe' : 'Subscribe' }}
        </button>
        <button class="action-btn" @click="showShare = !showShare">Share</button>
        <button
          v-if="canModerate"
          class="action-btn"
          @click="$emit('pin')"
        >
          {{ thread.is_pinned ? 'Unpin' : 'Pin' }}
        </button>
        <button
          v-if="canClose"
          class="action-btn"
          @click="$emit('close')"
        >
          {{ thread.status === 'open' ? 'Close' : 'Reopen' }}
        </button>
      </div>
    </div>
  </article>
</template>

<script>
import { ref, computed } from 'vue'
import { useStore } from 'vuex'
import { formatRelativeTime, formatNumber } from '../../utils/formatters'
import ThreadPoll from './ThreadPoll.vue'

export default {
  name: 'ThreadDetail',
  components: { ThreadPoll },
  props: {
    thread: { type: Object, required: true },
  },
  emits: ['subscribe', 'pin', 'close'],
  setup(props) {
    const store = useStore()
    const showShare = ref(false)

    const currentUser = computed(() => store.getters['auth/currentUser'])
    const canModerate = computed(
      () => currentUser.value && (currentUser.value.is_moderator || currentUser.value.is_staff)
    )
    const canClose = computed(
      () =>
        currentUser.value &&
        (currentUser.value.username === props.thread.author_username || canModerate.value)
    )

    return {
      showShare,
      canModerate,
      canClose,
      formatTime: formatRelativeTime,
      formatCount: formatNumber,
    }
  },
}
</script>

<style scoped>
.thread-detail {
  padding: 24px;
  margin-bottom: 20px;
}

.thread-header {
  margin-bottom: 16px;
}

.thread-badges {
  display: flex;
  gap: 6px;
  margin-bottom: 8px;
}

.badge {
  padding: 3px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
}
.badge-pinned { background: #fef3c7; color: #92400e; }
.badge-closed { background: #fee2e2; color: #991b1b; }

.thread-title {
  font-size: 24px;
  font-weight: 700;
  line-height: 1.3;
  margin-bottom: 12px;
}

.thread-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 14px;
  color: var(--text-secondary);
}

.author {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-primary);
  font-weight: 500;
}

.author-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  object-fit: cover;
}

.author-karma {
  font-size: 12px;
  color: var(--text-muted);
  background: var(--bg-tertiary);
  padding: 2px 8px;
  border-radius: 10px;
}

.thread-tags {
  display: flex;
  gap: 6px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.tag-chip {
  padding: 4px 12px;
  border-radius: 14px;
  font-size: 12px;
  border: 1px solid var(--border);
  color: var(--text-secondary);
}

.thread-body {
  font-size: 15px;
  line-height: 1.7;
  padding: 16px 0;
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
  word-break: break-word;
}

.thread-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 16px;
}

.vote-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.vote-btn {
  background: none;
  font-size: 16px;
  padding: 4px 8px;
  color: var(--text-muted);
}
.vote-btn:hover {
  color: var(--primary);
}

.vote-score {
  font-weight: 700;
  font-size: 18px;
}
.vote-score.positive {
  color: var(--success);
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.action-btn {
  padding: 6px 12px;
  font-size: 13px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  border: 1px solid var(--border);
  border-radius: 6px;
}
.action-btn:hover {
  background: var(--border);
}
.action-btn.active {
  background: var(--primary);
  color: white;
  border-color: var(--primary);
}
</style>
