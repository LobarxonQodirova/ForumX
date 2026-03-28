import { forumApi } from '../../api/forumApi'

export default {
  namespaced: true,

  state: () => ({
    categories: [],
    currentForum: null,
    forumStats: null,
    loading: false,
    error: null,
  }),

  getters: {
    allCategories: (state) => state.categories,
    currentForum: (state) => state.currentForum,
    getCategoryBySlug: (state) => (slug) =>
      state.categories.find((c) => c.slug === slug),
  },

  mutations: {
    SET_CATEGORIES(state, categories) {
      state.categories = categories
    },
    SET_CURRENT_FORUM(state, forum) {
      state.currentForum = forum
    },
    SET_FORUM_STATS(state, stats) {
      state.forumStats = stats
    },
    SET_LOADING(state, loading) {
      state.loading = loading
    },
    SET_ERROR(state, error) {
      state.error = error
    },
  },

  actions: {
    async fetchCategories({ commit }) {
      commit('SET_LOADING', true)
      try {
        const response = await forumApi.getCategories()
        commit('SET_CATEGORIES', response.data)
      } catch (error) {
        commit('SET_ERROR', 'Failed to load categories.')
      } finally {
        commit('SET_LOADING', false)
      }
    },

    async fetchForum({ commit }, slug) {
      commit('SET_LOADING', true)
      try {
        const response = await forumApi.getForum(slug)
        commit('SET_CURRENT_FORUM', response.data)
      } catch (error) {
        commit('SET_ERROR', 'Forum not found.')
      } finally {
        commit('SET_LOADING', false)
      }
    },

    async fetchForumStats({ commit }, slug) {
      try {
        const response = await forumApi.getForumStats(slug)
        commit('SET_FORUM_STATS', response.data)
      } catch (error) {
        commit('SET_ERROR', 'Failed to load forum stats.')
      }
    },

    async createForum({ dispatch }, forumData) {
      await forumApi.createForum(forumData)
      await dispatch('fetchCategories')
    },
  },
}
