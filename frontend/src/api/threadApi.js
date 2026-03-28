import api from './axiosConfig'

export const threadApi = {
  // Threads
  getThreads(params = {}) {
    return api.get('/threads/', { params })
  },

  getThread(slug) {
    return api.get(`/threads/${slug}/`)
  },

  createThread(data) {
    return api.post('/threads/', data)
  },

  updateThread(slug, data) {
    return api.patch(`/threads/${slug}/`, data)
  },

  deleteThread(slug) {
    return api.delete(`/threads/${slug}/`)
  },

  // Trending
  getTrending(params = {}) {
    return api.get('/threads/trending/', { params })
  },

  // Thread actions
  toggleSubscription(slug) {
    return api.post(`/threads/${slug}/subscribe/`)
  },

  pinThread(slug) {
    return api.post(`/threads/${slug}/pin/`)
  },

  closeThread(slug) {
    return api.post(`/threads/${slug}/close/`)
  },

  // Polls
  votePoll(slug, optionIds) {
    return api.post(`/threads/${slug}/vote_poll/`, { option_ids: optionIds })
  },

  // Tags
  getTags(params = {}) {
    return api.get('/tags/', { params })
  },

  createTag(data) {
    return api.post('/tags/', data)
  },
}

export default threadApi
