import api from '../../api/axiosConfig'

const TOKEN_KEY = 'forumx_access_token'
const REFRESH_KEY = 'forumx_refresh_token'

export default {
  namespaced: true,

  state: () => ({
    user: null,
    accessToken: localStorage.getItem(TOKEN_KEY) || null,
    refreshToken: localStorage.getItem(REFRESH_KEY) || null,
    loading: false,
    error: null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.accessToken && !!state.user,
    currentUser: (state) => state.user,
    isModerator: (state) =>
      state.user && (state.user.is_moderator || state.user.is_staff),
    userKarma: (state) =>
      state.user && state.user.profile ? state.user.profile.karma : 0,
  },

  mutations: {
    SET_USER(state, user) {
      state.user = user
    },
    SET_TOKENS(state, { access, refresh }) {
      state.accessToken = access
      state.refreshToken = refresh
      localStorage.setItem(TOKEN_KEY, access)
      localStorage.setItem(REFRESH_KEY, refresh)
    },
    CLEAR_AUTH(state) {
      state.user = null
      state.accessToken = null
      state.refreshToken = null
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(REFRESH_KEY)
    },
    SET_LOADING(state, loading) {
      state.loading = loading
    },
    SET_ERROR(state, error) {
      state.error = error
    },
  },

  actions: {
    async login({ commit, dispatch }, { email, password }) {
      commit('SET_LOADING', true)
      commit('SET_ERROR', null)
      try {
        const response = await api.post('/auth/login/', { email, password })
        commit('SET_TOKENS', {
          access: response.data.access,
          refresh: response.data.refresh,
        })
        await dispatch('fetchUser')
      } catch (error) {
        const message =
          error.response?.data?.detail || 'Invalid email or password.'
        commit('SET_ERROR', message)
        throw error
      } finally {
        commit('SET_LOADING', false)
      }
    },

    async register({ commit }, { username, email, password, password_confirm }) {
      commit('SET_LOADING', true)
      commit('SET_ERROR', null)
      try {
        const response = await api.post('/auth/register/', {
          username,
          email,
          password,
          password_confirm,
        })
        return response.data
      } catch (error) {
        const errors = error.response?.data || { detail: 'Registration failed.' }
        commit('SET_ERROR', errors)
        throw error
      } finally {
        commit('SET_LOADING', false)
      }
    },

    async fetchUser({ commit, state }) {
      if (!state.accessToken) return
      try {
        const response = await api.get('/auth/users/me/')
        commit('SET_USER', response.data)
      } catch (error) {
        commit('CLEAR_AUTH')
      }
    },

    async tryAutoLogin({ dispatch, state }) {
      if (state.accessToken) {
        await dispatch('fetchUser')
      }
    },

    async refreshToken({ commit, state }) {
      if (!state.refreshToken) {
        commit('CLEAR_AUTH')
        return
      }
      try {
        const response = await api.post('/auth/refresh/', {
          refresh: state.refreshToken,
        })
        commit('SET_TOKENS', {
          access: response.data.access,
          refresh: response.data.refresh || state.refreshToken,
        })
      } catch {
        commit('CLEAR_AUTH')
      }
    },

    logout({ commit }) {
      commit('CLEAR_AUTH')
    },

    async updateProfile({ commit }, profileData) {
      const response = await api.patch('/auth/users/me/', profileData)
      commit('SET_USER', response.data)
      return response.data
    },

    async changePassword(_, { old_password, new_password }) {
      await api.post('/auth/users/change_password/', {
        old_password,
        new_password,
      })
    },
  },
}
