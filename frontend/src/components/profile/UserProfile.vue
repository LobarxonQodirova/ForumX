<template>
  <div v-if="user" class="user-profile">
    <div class="profile-header card">
      <div class="profile-avatar">
        <img v-if="user.avatar" :src="user.avatar" :alt="user.username" />
        <span v-else class="avatar-placeholder large">
          {{ user.username[0].toUpperCase() }}
        </span>
      </div>
      <div class="profile-info">
        <h1 class="profile-username">{{ user.username }}</h1>
        <span class="profile-level">{{ user.reputation_level }}</span>
        <p v-if="user.bio" class="profile-bio">{{ user.bio }}</p>
        <div class="profile-meta">
          <span v-if="user.location">{{ user.location }}</span>
          <span v-if="user.website">
            <a :href="user.website" target="_blank">{{ user.website }}</a>
          </span>
          <span>Joined {{ formatTime(user.date_joined) }}</span>
          <span>Last seen {{ formatTime(user.last_seen) }}</span>
        </div>
      </div>
      <div class="profile-stats">
        <div class="stat-box">
          <span class="stat-val">{{ user.profile?.karma || 0 }}</span>
          <span class="stat-lbl">Karma</span>
        </div>
        <div class="stat-box">
          <span class="stat-val">{{ user.profile?.posts_count || 0 }}</span>
          <span class="stat-lbl">Posts</span>
        </div>
        <div class="stat-box">
          <span class="stat-val">{{ user.profile?.threads_count || 0 }}</span>
          <span class="stat-lbl">Threads</span>
        </div>
        <div class="stat-box">
          <span class="stat-val">{{ user.profile?.best_answers_count || 0 }}</span>
          <span class="stat-lbl">Best Answers</span>
        </div>
      </div>
    </div>

    <div class="profile-tabs">
      <button
        v-for="tab in tabs"
        :key="tab.id"
        class="tab-btn"
        :class="{ active: activeTab === tab.id }"
        @click="activeTab = tab.id"
      >
        {{ tab.label }}
      </button>
    </div>

    <div class="profile-content">
      <BadgeList v-if="activeTab === 'badges'" :username="user.username" />
      <ReputationHistory v-if="activeTab === 'reputation'" :username="user.username" />
      <div v-if="activeTab === 'threads'" class="tab-placeholder">
        Recent threads by {{ user.username }} will appear here.
      </div>
      <div v-if="activeTab === 'posts'" class="tab-placeholder">
        Recent posts by {{ user.username }} will appear here.
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { formatRelativeTime } from '../../utils/formatters'
import BadgeList from './BadgeList.vue'
import ReputationHistory from './ReputationHistory.vue'

export default {
  name: 'UserProfile',
  components: { BadgeList, ReputationHistory },
  props: {
    user: { type: Object, required: true },
  },
  setup() {
    const activeTab = ref('badges')
    const tabs = [
      { id: 'badges', label: 'Badges' },
      { id: 'reputation', label: 'Reputation' },
      { id: 'threads', label: 'Threads' },
      { id: 'posts', label: 'Posts' },
    ]

    return { activeTab, tabs, formatTime: formatRelativeTime }
  },
}
</script>

<style scoped>
.profile-header {
  display: flex;
  gap: 24px;
  padding: 24px;
  margin-bottom: 20px;
}

.profile-avatar img {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  object-fit: cover;
}

.avatar-placeholder.large {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: var(--primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36px;
  font-weight: 700;
}

.profile-info {
  flex: 1;
}

.profile-username {
  font-size: 24px;
  font-weight: 700;
}

.profile-level {
  display: inline-block;
  padding: 3px 12px;
  background: var(--primary);
  color: white;
  border-radius: 14px;
  font-size: 12px;
  font-weight: 600;
  margin-top: 4px;
}

.profile-bio {
  margin-top: 10px;
  color: var(--text-secondary);
  font-size: 14px;
}

.profile-meta {
  display: flex;
  gap: 16px;
  margin-top: 10px;
  font-size: 13px;
  color: var(--text-muted);
  flex-wrap: wrap;
}

.profile-stats {
  display: flex;
  gap: 12px;
  flex-shrink: 0;
}

.stat-box {
  text-align: center;
  padding: 8px 14px;
  background: var(--bg-tertiary);
  border-radius: var(--radius);
}

.stat-val {
  display: block;
  font-size: 20px;
  font-weight: 700;
  color: var(--primary);
}

.stat-lbl {
  font-size: 11px;
  color: var(--text-muted);
  text-transform: uppercase;
}

.profile-tabs {
  display: flex;
  gap: 2px;
  border-bottom: 2px solid var(--border);
  margin-bottom: 16px;
}

.tab-btn {
  padding: 10px 20px;
  font-size: 14px;
  font-weight: 500;
  background: none;
  color: var(--text-secondary);
  border-bottom: 2px solid transparent;
  margin-bottom: -2px;
}
.tab-btn:hover {
  color: var(--primary);
}
.tab-btn.active {
  color: var(--primary);
  border-bottom-color: var(--primary);
}

.tab-placeholder {
  text-align: center;
  padding: 40px;
  color: var(--text-muted);
}

@media (max-width: 768px) {
  .profile-header {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }
  .profile-meta {
    justify-content: center;
  }
  .profile-stats {
    flex-wrap: wrap;
    justify-content: center;
  }
}
</style>
