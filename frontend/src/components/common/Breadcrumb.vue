<template>
  <nav v-if="crumbs.length > 1" class="breadcrumb" aria-label="Breadcrumb">
    <ol class="breadcrumb-list">
      <li v-for="(crumb, index) in crumbs" :key="index" class="breadcrumb-item">
        <router-link v-if="crumb.to" :to="crumb.to" class="breadcrumb-link">
          {{ crumb.label }}
        </router-link>
        <span v-else class="breadcrumb-current">{{ crumb.label }}</span>
        <span v-if="index < crumbs.length - 1" class="breadcrumb-sep">/</span>
      </li>
    </ol>
  </nav>
</template>

<script>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useStore } from 'vuex'

export default {
  name: 'AppBreadcrumb',
  setup() {
    const route = useRoute()
    const store = useStore()

    const crumbs = computed(() => {
      const items = [{ label: 'Home', to: '/' }]

      if (route.name === 'Forum') {
        const forum = store.state.forums.currentForum
        items.push({
          label: forum ? forum.name : route.params.slug,
          to: null,
        })
      }

      if (route.name === 'Thread') {
        const thread = store.state.threads.currentThread
        if (thread) {
          items.push({
            label: thread.forum_name,
            to: `/forums/${thread.forum_slug}`,
          })
          items.push({ label: thread.title, to: null })
        }
      }

      if (route.name === 'Profile') {
        items.push({ label: `@${route.params.username}`, to: null })
      }

      if (route.name === 'Moderation') {
        items.push({ label: 'Moderation Panel', to: null })
      }

      if (route.name === 'Search') {
        items.push({ label: 'Search', to: null })
      }

      return items
    })

    return { crumbs }
  },
}
</script>

<style scoped>
.breadcrumb {
  margin-bottom: 16px;
}

.breadcrumb-list {
  list-style: none;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
  font-size: 13px;
}

.breadcrumb-link {
  color: var(--text-secondary);
}
.breadcrumb-link:hover {
  color: var(--primary);
}

.breadcrumb-current {
  color: var(--text-primary);
  font-weight: 500;
}

.breadcrumb-sep {
  color: var(--text-muted);
  margin: 0 2px;
}
</style>
