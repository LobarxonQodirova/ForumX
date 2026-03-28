import { createStore } from 'vuex'
import auth from './modules/auth'
import forums from './modules/forums'
import threads from './modules/threads'

export default createStore({
  modules: {
    auth,
    forums,
    threads,
  },

  state: {
    globalLoading: false,
    notifications: [],
    toastMessages: [],
  },

  mutations: {
    SET_GLOBAL_LOADING(state, loading) {
      state.globalLoading = loading
    },
    ADD_TOAST(state, toast) {
      const id = Date.now()
      state.toastMessages.push({ id, ...toast })
      setTimeout(() => {
        state.toastMessages = state.toastMessages.filter((t) => t.id !== id)
      }, toast.duration || 4000)
    },
    REMOVE_TOAST(state, id) {
      state.toastMessages = state.toastMessages.filter((t) => t.id !== id)
    },
  },

  actions: {
    showToast({ commit }, { message, type = 'info', duration = 4000 }) {
      commit('ADD_TOAST', { message, type, duration })
    },
  },
})
