import { threadApi } from '../../api/threadApi'

export default {
  namespaced: true,

  state: () => ({
    threads: [],
    currentThread: null,
    trendingThreads: [],
    pagination: {
      count: 0,
      next: null,
      previous: null,
      currentPage: 1,
    },
    filters: {
      forum: null,
      tag: null,
      status: null,
      ordering: '-created_at',
    },
    loading: false,
    error: null,
  }),

  getters: {
    allThreads: (state) => state.threads,
    currentThread: (state) => state.currentThread,
    trendingThreads: (state) => state.trendingThreads,
    isLoading: (state) => state.loading,
    totalPages: (state) => Math.ceil(state.pagination.count / 20),
  },

  mutations: {
    SET_THREADS(state, { results, count, next, previous }) {
      state.threads = results
      state.pagination = {
        ...state.pagination,
        count,
        next,
        previous,
      }
    },
    SET_CURRENT_THREAD(state, thread) {
      state.currentThread = thread
    },
    SET_TRENDING(state, threads) {
      state.trendingThreads = threads
    },
    SET_FILTERS(state, filters) {
      state.filters = { ...state.filters, ...filters }
    },
    SET_PAGE(state, page) {
      state.pagination.currentPage = page
    },
    SET_LOADING(state, loading) {
      state.loading = loading
    },
    SET_ERROR(state, error) {
      state.error = error
    },
    UPDATE_THREAD_SUBSCRIPTION(state, { subscribed }) {
      if (state.currentThread) {
        state.currentThread.is_subscribed = subscribed
      }
    },
  },

  actions: {
    async fetchThreads({ commit, state }, { page = 1 } = {}) {
      commit('SET_LOADING', true)
      commit('SET_PAGE', page)
      try {
        const params = {
          page,
          ordering: state.filters.ordering,
        }
        if (state.filters.forum) params.forum = state.filters.forum
        if (state.filters.tag) params.tag = state.filters.tag
        if (state.filters.status) params.status = state.filters.status

        const response = await threadApi.getThreads(params)
        commit('SET_THREADS', response.data)
      } catch (error) {
        commit('SET_ERROR', 'Failed to load threads.')
      } finally {
        commit('SET_LOADING', false)
      }
    },

    async fetchThread({ commit }, slug) {
      commit('SET_LOADING', true)
      try {
        const response = await threadApi.getThread(slug)
        commit('SET_CURRENT_THREAD', response.data)
      } catch (error) {
        commit('SET_ERROR', 'Thread not found.')
      } finally {
        commit('SET_LOADING', false)
      }
    },

    async fetchTrending({ commit }) {
      try {
        const response = await threadApi.getTrending()
        commit('SET_TRENDING', response.data)
      } catch (error) {
        commit('SET_ERROR', 'Failed to load trending threads.')
      }
    },

    async createThread({ dispatch }, threadData) {
      const response = await threadApi.createThread(threadData)
      return response.data
    },

    async toggleSubscription({ commit }, slug) {
      const response = await threadApi.toggleSubscription(slug)
      commit('UPDATE_THREAD_SUBSCRIPTION', response.data)
      return response.data
    },

    setFilters({ commit, dispatch }, filters) {
      commit('SET_FILTERS', filters)
      dispatch('fetchThreads')
    },
  },
}
