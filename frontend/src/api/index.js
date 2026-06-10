import axios from 'axios'

const API_BASE = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000
})

api.interceptors.request.use(config => {
  if (config.url.includes('/admin/')) {
    const token = sessionStorage.getItem('admin_token')
    if (token) {
      config.headers['X-Admin-Token'] = token
    }
  }
  return config
})

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response && error.response.status === 401) {
      sessionStorage.removeItem('admin_token')
      window.location.href = '/admin'
    }
    return Promise.reject(error)
  }
)

export default api
