import axios from 'axios'
import { ElMessage } from 'element-plus'

let userStore = null

export const setUserStore = (store) => {
  userStore = store
}

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

api.interceptors.request.use(
  (config) => {
    if (userStore && userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    let message = '请求失败'
    const detail = error.response?.data?.detail
    
    if (detail) {
      if (Array.isArray(detail)) {
        message = detail.map(item => item.msg || item).join('; ')
      } else if (typeof detail === 'string') {
        message = detail
      } else {
        message = JSON.stringify(detail)
      }
    }
    
    ElMessage.error(message)
    
    if (error.response?.status === 401) {
      if (userStore) {
        userStore.logout()
      }
      window.location.href = '/login'
    }
    
    return Promise.reject(error)
  }
)

export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', new URLSearchParams({
    username: data.username,
    password: data.password
  }), {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
  }),
  getCurrentUser: () => api.get('/auth/me')
}

export const courtApi = {
  getList: (params) => api.get('/courts/', { params }),
  getDetail: (id) => api.get(`/courts/${id}`),
  create: (data) => api.post('/courts/', data),
  update: (id, data) => api.put(`/courts/${id}`, data),
  delete: (id) => api.delete(`/courts/${id}`)
}

export const slotApi = {
  getList: (params) => api.get('/slots/', { params }),
  getDetail: (id) => api.get(`/slots/${id}`),
  create: (data) => api.post('/slots/', data),
  update: (id, data) => api.put(`/slots/${id}`, data),
  delete: (id) => api.delete(`/slots/${id}`)
}

export const orderApi = {
  getList: (params) => api.get('/orders/', { params }),
  getDetail: (id) => api.get(`/orders/${id}`),
  create: (data) => api.post('/orders/', data),
  pay: (id) => api.post(`/orders/${id}/pay`),
  cancel: (id) => api.post(`/orders/${id}/cancel`)
}

export const adminApi = {
  getUsers: () => api.get('/admin/users'),
  getUser: (id) => api.get(`/admin/users/${id}`),
  updateUserRole: (id, role) => api.put(`/admin/users/${id}/role?role=${role}`),
  deleteUser: (id) => api.delete(`/admin/users/${id}`),
  getPendingOrders: () => api.get('/admin/orders/pending'),
  completeOrder: (id) => api.put(`/admin/orders/${id}/complete`)
}

export const statisticsApi = {
  getOverview: () => api.get('/statistics/overview'),
  getDaily: (days) => api.get(`/statistics/daily?days=${days}`),
  getTopUsers: (limit) => api.get(`/statistics/top-users?limit=${limit}`)
}

export default api
