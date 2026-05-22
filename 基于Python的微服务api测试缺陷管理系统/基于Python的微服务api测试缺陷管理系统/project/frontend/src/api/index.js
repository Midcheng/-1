import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 15000
})

// Request interceptor
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor
api.interceptors.response.use(
  response => response.data,
  error => {
    const { response } = error
    if (response) {
      switch (response.status) {
        case 401:
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          router.push('/login')
          ElMessage.error('登录已过期，请重新登录')
          break
        case 403:
          ElMessage.error(response.data?.detail || '权限不足')
          break
        case 400:
          ElMessage.error(response.data?.detail || '请求错误')
          break
        default:
          ElMessage.error(response.data?.detail || '服务器错误')
      }
    }
    return Promise.reject(error)
  }
)

// Auth APIs
export const authApi = {
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
  getUsers: () => api.get('/auth/users'),
  createUser: (data) => api.post('/auth/users', data)
}

// Project APIs
export const projectApi = {
  list: (params) => api.get('/projects', { params }),
  get: (id) => api.get(`/projects/${id}`),
  create: (data) => api.post('/projects', data),
  update: (id, data) => api.put(`/projects/${id}`, data),
  delete: (id) => api.delete(`/projects/${id}`)
}

// Module APIs
export const moduleApi = {
  list: (params) => api.get('/modules', { params }),
  create: (data) => api.post('/modules', data),
  update: (id, data) => api.put(`/modules/${id}`, data),
  delete: (id) => api.delete(`/modules/${id}`)
}

// Test Case APIs
export const testCaseApi = {
  list: (params) => api.get('/testcases', { params }),
  get: (id) => api.get(`/testcases/${id}`),
  create: (data) => api.post('/testcases', data),
  update: (id, data) => api.put(`/testcases/${id}`, data),
  delete: (id) => api.delete(`/testcases/${id}`)
}

// Execution APIs
export const executionApi = {
  list: (params) => api.get('/executions', { params }),
  get: (id) => api.get(`/executions/${id}`),
  create: (data) => api.post('/executions', data),
  import: (formData) => api.post('/executions/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  batchDelete: (ids) => api.delete('/executions', { params: { ids: ids.split(',').map(Number) }, paramsSerializer: params => {
    const searchParams = new URLSearchParams()
    if (params.ids) params.ids.forEach(id => searchParams.append('ids', id))
    return searchParams.toString()
  }})
}

// Defect APIs
export const defectApi = {
  list: (params) => api.get('/defects', { params }),
  get: (id) => api.get(`/defects/${id}`),
  create: (data) => api.post('/defects', data),
  update: (id, data) => api.put(`/defects/${id}`, data),
  delete: (id) => api.delete(`/defects/${id}`),
  updateStatus: (id, data) => api.put(`/defects/${id}/status`, data),
  addComment: (id, data) => api.post(`/defects/${id}/comments`, data),
  uploadAttachment: (id, formData) => api.post(`/defects/${id}/attachments`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  getStats: () => api.get('/defects/stats')
}

// Statistics APIs
export const statisticsApi = {
  dashboard: () => api.get('/statistics/dashboard'),
  statusDistribution: (params) => api.get('/statistics/defect-status-distribution', { params }),
  trend: (params) => api.get('/statistics/defect-trend', { params }),
  moduleDistribution: (params) => api.get('/statistics/module-distribution', { params }),
  report: (params) => api.get('/statistics/report', { params })
}

export default api
