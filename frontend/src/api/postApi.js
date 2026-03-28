import api from './axiosConfig'

export const postApi = {
  // Posts
  getPosts(params = {}) {
    return api.get('/posts/', { params })
  },

  getPost(id) {
    return api.get(`/posts/${id}/`)
  },

  createPost(data) {
    return api.post('/posts/', data)
  },

  updatePost(id, data) {
    return api.patch(`/posts/${id}/`, data)
  },

  deletePost(id) {
    return api.delete(`/posts/${id}/`)
  },

  // Reactions
  reactToPost(id, reactionType) {
    return api.post(`/posts/${id}/react/`, { reaction_type: reactionType })
  },

  // Edit history
  getEditHistory(id) {
    return api.get(`/posts/${id}/edit_history/`)
  },

  // Reporting
  reportPost(id, data) {
    return api.post(`/posts/${id}/report/`, data)
  },

  // Best answer
  toggleBestAnswer(id) {
    return api.post(`/posts/${id}/best_answer/`)
  },

  // Search
  search(params = {}) {
    return api.get('/search/', { params })
  },

  searchSuggest(query) {
    return api.get('/search/suggest/', { params: { q: query } })
  },

  // Notifications
  getNotifications(params = {}) {
    return api.get('/notifications/', { params })
  },

  markNotificationRead(id) {
    return api.post(`/notifications/${id}/read/`)
  },

  markAllNotificationsRead() {
    return api.post('/notifications/read_all/')
  },

  // Moderation
  getModerationQueue(params = {}) {
    return api.get('/moderation/reports/', { params })
  },

  takeReportAction(id, data) {
    return api.post(`/moderation/reports/${id}/take_action/`, data)
  },

  banUser(data) {
    return api.post('/moderation/bans/', data)
  },

  unbanUser(id, data) {
    return api.post(`/moderation/bans/${id}/unban/`, data)
  },

  warnUser(data) {
    return api.post('/moderation/warnings/', data)
  },
}

export default postApi
