import api from './axiosConfig'

export const forumApi = {
  // Categories
  getCategories() {
    return api.get('/categories/')
  },

  getCategory(slug) {
    return api.get(`/categories/${slug}/`)
  },

  createCategory(data) {
    return api.post('/categories/', data)
  },

  updateCategory(slug, data) {
    return api.patch(`/categories/${slug}/`, data)
  },

  // Forums
  getForums(params = {}) {
    return api.get('/forums/', { params })
  },

  getForum(slug) {
    return api.get(`/forums/${slug}/`)
  },

  getForumStats(slug) {
    return api.get(`/forums/${slug}/stats/`)
  },

  createForum(data) {
    return api.post('/forums/', data)
  },

  updateForum(slug, data) {
    return api.patch(`/forums/${slug}/`, data)
  },

  getForumPermissions(slug) {
    return api.get(`/forums/${slug}/permissions/`)
  },

  setForumPermission(slug, data) {
    return api.post(`/forums/${slug}/permissions/`, data)
  },
}

export default forumApi
