<template>
  <div
    class="post-item"
    :id="`post-${post.id}`"
    :class="{ 'best-answer': post.is_best_answer, nested: post.depth > 0 }"
    :style="{ marginLeft: Math.min(post.depth || 0, 4) * 24 + 'px' }"
  >
    <div class="post-sidebar">
      <router-link :to="`/profile/${post.author_username}`" class="post-avatar">
        <img v-if="post.author_avatar" :src="post.author_avatar" :alt="post.author_username" />
        <span v-else class="avatar-placeholder">{{ post.author_username[0].toUpperCase() }}</span>
      </router-link>
      <div class="post-votes">
        <button class="vote-btn" :class="{ active: post.user_reaction === 'upvote' }" @click="react('upvote')">
          &#9650;
        </button>
        <span class="vote-score">{{ post.score }}</span>
        <button class="vote-btn" :class="{ active: post.user_reaction === 'downvote' }" @click="react('downvote')">
          &#9660;
        </button>
      </div>
    </div>

    <div class="post-main">
      <div class="post-header">
        <router-link :to="`/profile/${post.author_username}`" class="post-author">
          {{ post.author_username }}
        </router-link>
        <span class="author-level">{{ post.author_reputation_level }}</span>
        <span v-if="post.is_best_answer" class="best-answer-badge">Best Answer</span>
        <span class="post-time">{{ formatTime(post.created_at) }}</span>
        <span v-if="post.edit_count > 0" class="edited-badge" @click="showEdits = !showEdits">
          edited ({{ post.edit_count }}x)
        </span>
      </div>

      <div class="post-body" v-html="post.content_html || post.content"></div>

      <PostReactions :post="post" />

      <div class="post-footer">
        <button class="footer-btn" @click="$emit('reply', post)">Reply</button>
        <button
          v-if="isOwner || isModerator"
          class="footer-btn"
          @click="$emit('edit', post)"
        >
          Edit
        </button>
        <button class="footer-btn" @click="showReportForm = true">Report</button>
        <button
          v-if="canMarkBest"
          class="footer-btn best-btn"
          @click="$emit('best-answer', post)"
        >
          {{ post.is_best_answer ? 'Remove Best' : 'Mark Best' }}
        </button>
        <button
          v-if="isOwner || isModerator"
          class="footer-btn danger"
          @click="$emit('delete', post)"
        >
          Delete
        </button>
      </div>

      <div v-if="showReportForm" class="report-form">
        <select v-model="reportReason">
          <option value="" disabled>Select reason</option>
          <option value="spam">Spam</option>
          <option value="harassment">Harassment</option>
          <option value="inappropriate">Inappropriate Content</option>
          <option value="misinformation">Misinformation</option>
          <option value="off_topic">Off Topic</option>
          <option value="other">Other</option>
        </select>
        <textarea v-model="reportDescription" placeholder="Additional details..." rows="2"></textarea>
        <div class="report-actions">
          <button class="btn-secondary" @click="showReportForm = false">Cancel</button>
          <button class="btn-danger" @click="submitReport" :disabled="!reportReason">Report</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useStore } from 'vuex'
import { formatRelativeTime } from '../../utils/formatters'
import { postApi } from '../../api/postApi'
import PostReactions from './PostReactions.vue'

export default {
  name: 'PostItem',
  components: { PostReactions },
  props: {
    post: { type: Object, required: true },
    threadAuthor: { type: String, default: '' },
  },
  emits: ['reply', 'edit', 'delete', 'best-answer', 'refresh'],
  setup(props, { emit }) {
    const store = useStore()
    const showReportForm = ref(false)
    const showEdits = ref(false)
    const reportReason = ref('')
    const reportDescription = ref('')

    const currentUser = computed(() => store.getters['auth/currentUser'])
    const isOwner = computed(
      () => currentUser.value?.username === props.post.author_username
    )
    const isModerator = computed(() => store.getters['auth/isModerator'])
    const canMarkBest = computed(
      () => currentUser.value?.username === props.threadAuthor
    )

    const react = async (type) => {
      try {
        await postApi.reactToPost(props.post.id, type)
        emit('refresh')
      } catch (err) {
        console.error('Reaction failed:', err)
      }
    }

    const submitReport = async () => {
      try {
        await postApi.reportPost(props.post.id, {
          reason: reportReason.value,
          description: reportDescription.value,
        })
        showReportForm.value = false
        reportReason.value = ''
        reportDescription.value = ''
        store.dispatch('showToast', { message: 'Post reported.', type: 'success' })
      } catch (err) {
        store.dispatch('showToast', {
          message: err.response?.data?.detail || 'Failed to report post.',
          type: 'error',
        })
      }
    }

    return {
      showReportForm,
      showEdits,
      reportReason,
      reportDescription,
      isOwner,
      isModerator,
      canMarkBest,
      react,
      submitReport,
      formatTime: formatRelativeTime,
    }
  },
}
</script>

<style scoped>
.post-item {
  display: flex;
  gap: 14px;
  padding: 16px;
  border-bottom: 1px solid var(--border);
  background: var(--bg-primary);
}
.post-item.best-answer {
  border-left: 3px solid var(--success);
  background: #f0fdf4;
}
.post-item.nested {
  border-left: 2px solid var(--bg-tertiary);
}

.post-sidebar {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  min-width: 48px;
}

.post-avatar img {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.avatar-placeholder {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
}

.post-votes {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.vote-btn {
  background: none;
  color: var(--text-muted);
  font-size: 14px;
  padding: 2px;
}
.vote-btn:hover { color: var(--primary); }
.vote-btn.active { color: var(--primary); font-weight: bold; }

.vote-score {
  font-weight: 700;
  font-size: 14px;
}

.post-main {
  flex: 1;
  min-width: 0;
}

.post-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  flex-wrap: wrap;
  font-size: 13px;
}

.post-author {
  font-weight: 600;
  color: var(--primary);
}

.author-level {
  background: var(--bg-tertiary);
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  color: var(--text-muted);
}

.best-answer-badge {
  background: var(--success);
  color: white;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
}

.post-time {
  color: var(--text-muted);
}

.edited-badge {
  color: var(--text-muted);
  font-style: italic;
  cursor: pointer;
}
.edited-badge:hover {
  color: var(--primary);
}

.post-body {
  font-size: 14px;
  line-height: 1.6;
  word-break: break-word;
}

.post-footer {
  display: flex;
  gap: 8px;
  margin-top: 10px;
}

.footer-btn {
  background: none;
  color: var(--text-muted);
  font-size: 12px;
  padding: 4px 8px;
}
.footer-btn:hover {
  color: var(--primary);
  background: var(--bg-tertiary);
  border-radius: 4px;
}
.footer-btn.danger:hover { color: var(--danger); }
.footer-btn.best-btn { color: var(--success); font-weight: 500; }

.report-form {
  margin-top: 10px;
  padding: 12px;
  background: var(--bg-tertiary);
  border-radius: var(--radius);
}

.report-form select,
.report-form textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid var(--border);
  border-radius: 6px;
  font-size: 13px;
  margin-bottom: 8px;
}

.report-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}
</style>
