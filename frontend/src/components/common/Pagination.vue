<template>
  <nav v-if="totalPages > 1" class="pagination">
    <button
      class="page-btn"
      :disabled="currentPage <= 1"
      @click="changePage(currentPage - 1)"
    >
      &laquo; Prev
    </button>

    <button
      v-for="page in visiblePages"
      :key="page"
      class="page-btn"
      :class="{ active: page === currentPage, ellipsis: page === '...' }"
      :disabled="page === '...'"
      @click="page !== '...' && changePage(page)"
    >
      {{ page }}
    </button>

    <button
      class="page-btn"
      :disabled="currentPage >= totalPages"
      @click="changePage(currentPage + 1)"
    >
      Next &raquo;
    </button>
  </nav>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'AppPagination',
  props: {
    currentPage: { type: Number, required: true },
    totalPages: { type: Number, required: true },
    maxVisible: { type: Number, default: 5 },
  },
  emits: ['page-change'],
  setup(props, { emit }) {
    const visiblePages = computed(() => {
      const pages = []
      const total = props.totalPages
      const current = props.currentPage
      const max = props.maxVisible

      if (total <= max + 2) {
        for (let i = 1; i <= total; i++) pages.push(i)
        return pages
      }

      pages.push(1)

      let start = Math.max(2, current - Math.floor(max / 2))
      let end = Math.min(total - 1, start + max - 1)
      start = Math.max(2, end - max + 1)

      if (start > 2) pages.push('...')
      for (let i = start; i <= end; i++) pages.push(i)
      if (end < total - 1) pages.push('...')

      pages.push(total)
      return pages
    })

    const changePage = (page) => {
      if (page >= 1 && page <= props.totalPages && page !== props.currentPage) {
        emit('page-change', page)
      }
    }

    return { visiblePages, changePage }
  },
}
</script>

<style scoped>
.pagination {
  display: flex;
  justify-content: center;
  gap: 4px;
  margin: 24px 0;
}

.page-btn {
  padding: 8px 14px;
  border: 1px solid var(--border);
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 14px;
  border-radius: 6px;
}

.page-btn:hover:not(:disabled):not(.active) {
  background: var(--bg-tertiary);
}

.page-btn.active {
  background: var(--primary);
  color: white;
  border-color: var(--primary);
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-btn.ellipsis {
  border: none;
  background: none;
  cursor: default;
}
</style>
