<template>
  <aside class="sidebar" :class="{ open }">
    <div class="sidebar-section">
      <h3 class="sidebar-title">Categories</h3>
      <ul class="sidebar-list">
        <li v-for="category in categories" :key="category.id">
          <button
            class="sidebar-link"
            :class="{ active: activeCategory === category.slug }"
            @click="selectCategory(category)"
          >
            <span class="cat-icon">{{ category.icon || '&#128194;' }}</span>
            <span class="cat-name">{{ category.name }}</span>
            <span class="cat-count">{{ category.forum_count }}</span>
          </button>
        </li>
      </ul>
    </div>

    <div class="sidebar-section">
      <h3 class="sidebar-title">Trending Tags</h3>
      <div class="tag-cloud">
        <router-link
          v-for="tag in trendingTags"
          :key="tag.id"
          :to="{ name: 'Home', query: { tag: tag.slug } }"
          class="tag-chip"
          :style="{ borderColor: tag.color }"
        >
          {{ tag.name }}
        </router-link>
      </div>
    </div>

    <div class="sidebar-section">
      <h3 class="sidebar-title">Quick Links</h3>
      <ul class="sidebar-list">
        <li>
          <router-link to="/" class="sidebar-link" @click="$emit('close')">
            Home
          </router-link>
        </li>
        <li>
          <router-link to="/search" class="sidebar-link" @click="$emit('close')">
            Search
          </router-link>
        </li>
        <li v-if="isAuthenticated">
          <router-link
            :to="`/profile/${currentUser?.username}`"
            class="sidebar-link"
            @click="$emit('close')"
          >
            My Profile
          </router-link>
        </li>
      </ul>
    </div>

    <div class="sidebar-section sidebar-stats">
      <h3 class="sidebar-title">Community Stats</h3>
      <div class="stat-row">
        <span>Members</span>
        <strong>{{ stats.memberCount }}</strong>
      </div>
      <div class="stat-row">
        <span>Threads</span>
        <strong>{{ stats.threadCount }}</strong>
      </div>
      <div class="stat-row">
        <span>Posts</span>
        <strong>{{ stats.postCount }}</strong>
      </div>
    </div>
  </aside>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { threadApi } from '../../api/threadApi'

export default {
  name: 'AppSidebar',
  props: {
    open: { type: Boolean, default: false },
  },
  emits: ['close'],
  setup(_, { emit }) {
    const store = useStore()
    const router = useRouter()
    const activeCategory = ref(null)
    const trendingTags = ref([])
    const stats = ref({ memberCount: 0, threadCount: 0, postCount: 0 })

    const categories = computed(() => store.getters['forums/allCategories'])
    const isAuthenticated = computed(() => store.getters['auth/isAuthenticated'])
    const currentUser = computed(() => store.getters['auth/currentUser'])

    const selectCategory = (category) => {
      activeCategory.value = category.slug
      router.push({ name: 'Home', query: { category: category.slug } })
      emit('close')
    }

    onMounted(async () => {
      store.dispatch('forums/fetchCategories')
      try {
        const res = await threadApi.getTags({ ordering: '-usage_count', page_size: 10 })
        trendingTags.value = res.data.results || res.data || []
      } catch {
        trendingTags.value = []
      }
    })

    return {
      categories,
      activeCategory,
      trendingTags,
      stats,
      isAuthenticated,
      currentUser,
      selectCategory,
    }
  },
}
</script>

<style scoped>
.sidebar {
  width: 260px;
  flex-shrink: 0;
}

.sidebar-section {
  background: var(--bg-primary);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px;
  margin-bottom: 16px;
}

.sidebar-title {
  font-size: 13px;
  font-weight: 600;
  text-transform: uppercase;
  color: var(--text-muted);
  margin-bottom: 12px;
  letter-spacing: 0.5px;
}

.sidebar-list {
  list-style: none;
}

.sidebar-link {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 6px;
  color: var(--text-primary);
  font-size: 14px;
  background: none;
  width: 100%;
  text-align: left;
  text-decoration: none;
}
.sidebar-link:hover {
  background: var(--bg-tertiary);
  text-decoration: none;
}
.sidebar-link.active {
  background: var(--primary);
  color: white;
}

.cat-count {
  margin-left: auto;
  font-size: 12px;
  color: var(--text-muted);
  background: var(--bg-tertiary);
  padding: 2px 8px;
  border-radius: 10px;
}

.tag-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.tag-chip {
  padding: 4px 10px;
  border-radius: 14px;
  font-size: 12px;
  border: 1px solid var(--border);
  color: var(--text-secondary);
  background: var(--bg-tertiary);
}
.tag-chip:hover {
  background: var(--border);
  text-decoration: none;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 14px;
  color: var(--text-secondary);
}

@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    left: -280px;
    top: 60px;
    bottom: 0;
    z-index: 90;
    background: var(--bg-secondary);
    padding: 16px;
    overflow-y: auto;
    transition: left 0.3s ease;
    box-shadow: var(--shadow-md);
  }
  .sidebar.open {
    left: 0;
  }
}
</style>
