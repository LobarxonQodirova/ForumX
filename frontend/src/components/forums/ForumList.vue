<template>
  <div class="forum-list">
    <div v-for="category in categories" :key="category.id" class="category-group">
      <div class="category-header">
        <span class="category-icon">{{ category.icon || '&#128194;' }}</span>
        <h2 class="category-name">{{ category.name }}</h2>
        <span v-if="category.description" class="category-desc">{{ category.description }}</span>
      </div>
      <div class="forums-grid">
        <ForumCard
          v-for="forum in category.forums"
          :key="forum.id"
          :forum="forum"
        />
      </div>
    </div>
    <div v-if="!categories.length && !loading" class="empty-state">
      <p>No forums available yet.</p>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useStore } from 'vuex'
import ForumCard from './ForumCard.vue'

export default {
  name: 'ForumList',
  components: { ForumCard },
  setup() {
    const store = useStore()
    const categories = computed(() => store.getters['forums/allCategories'])
    const loading = computed(() => store.state.forums.loading)
    return { categories, loading }
  },
}
</script>

<style scoped>
.category-group {
  margin-bottom: 28px;
}

.category-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid var(--primary);
}

.category-icon {
  font-size: 20px;
}

.category-name {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
}

.category-desc {
  font-size: 13px;
  color: var(--text-muted);
  margin-left: auto;
}

.forums-grid {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: var(--text-muted);
}
</style>
