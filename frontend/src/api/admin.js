import api from './index'

export function adminLogin(password) {
  return api.post('/admin/login/', { password })
}

export function adminVerify(token) {
  return api.post('/admin/verify/', { token })
}

export function getDataStatus() {
  return api.get('/admin/data/status/')
}

export function fetchAllData() {
  return api.post('/admin/data/fetch-all/')
}

export function fetchDataSource(source) {
  return api.post(`/admin/data/fetch/${source}/`)
}

export function getDataLogs() {
  return api.get('/admin/data/logs/')
}

export function getAdminArticles(params) {
  return api.get('/admin/knowledge/articles/', { params })
}

export function getAdminArticle(id) {
  return api.get(`/admin/knowledge/articles/${id}/`)
}

export function createArticle(data) {
  return api.post('/admin/knowledge/articles/', data)
}

export function updateArticle(id, data) {
  return api.put(`/admin/knowledge/articles/${id}/`, data)
}

export function deleteArticle(id) {
  return api.delete(`/admin/knowledge/articles/${id}/`)
}

export function getModelInfo() {
  return api.get('/admin/model/info/')
}

export function retrainModel() {
  return api.post('/admin/model/retrain/')
}

export function getSystemConfigs() {
  return api.get('/admin/system/config/')
}

export function updateSystemConfig(key, value) {
  return api.put('/admin/system/config/update/', { key, value })
}
