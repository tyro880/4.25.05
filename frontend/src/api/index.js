import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '../router'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  withCredentials: true
})

api.interceptors.response.use(
  response => {
    const res = response.data
    if (res.code === 401) {
      ElMessage.error('请先登录')
      localStorage.removeItem('user')
      router.push('/login')
      return Promise.reject(new Error(res.message || 'Error'))
    }
    return response
  },
  error => {
    ElMessage.error(error.message || '请求失败')
    return Promise.reject(error)
  }
)

export const userApi = {
  register: (data) => api.post('/user/register', data),
  login: (data) => api.post('/user/login', data),
  logout: () => api.post('/user/logout'),
  getInfo: () => api.get('/user/info'),
  recharge: (amount) => api.post('/user/recharge', { amount }),
  getOrders: () => api.get('/user/orders')
}

export const bikeApi = {
  getList: () => api.get('/bikes'),
  getInfo: (bikeCode) => api.get(`/bikes/${bikeCode}`)
}

export const rideApi = {
  start: (bikeCode) => api.post('/ride/start', { bike_code: bikeCode }),
  getCurrent: () => api.get('/ride/current'),
  end: () => api.post('/ride/end'),
  reportFault: (bikeCode, reason, endRide, faultType) => api.post('/ride/report', { 
    bike_code: bikeCode, 
    reason: reason,
    end_ride: endRide,
    fault_type: faultType
  })
}

export const adminApi = {
  getBikes: () => api.get('/admin/bikes'),
  addBike: (data) => api.post('/admin/bikes', data),
  markFault: (bikeId, data) => api.post(`/admin/bikes/${bikeId}/fault`, data),
  repairBike: (bikeId) => api.post(`/admin/bikes/${bikeId}/repair`),
  getOrders: (params) => api.get('/admin/orders', { params }),
  getUsers: () => api.get('/admin/users'),
  getRepairTickets: (params) => api.get('/admin/repair-tickets', { params }),
  resolveRepairTicket: (ticketId, data) => api.post(`/admin/repair-tickets/${ticketId}/resolve`, data)
}

export default api
