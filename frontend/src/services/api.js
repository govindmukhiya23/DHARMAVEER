import axios from 'axios'
import { useAuthStore } from '../store/authStore'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth API
export const authAPI = {
  login: (email, password) => 
    api.post('/auth/login', { email, password }),
  
  register: (data) => 
    api.post('/auth/register', data),
  
  getMe: () => 
    api.get('/auth/me'),
  
  logout: () => 
    api.post('/auth/logout'),
}

// Posts API
export const postsAPI = {
  getVerified: (params) => 
    api.get('/posts/verified', { params }),
  
  getFake: (params) => 
    api.get('/posts/fake', { params }),
  
  getReal: (params) => 
    api.get('/posts/real', { params }),
  
  getById: (postId) => 
    api.get(`/posts/${postId}`),
}

// Analysis API
export const analysisAPI = {
  analyzeText: (data) => 
    api.post('/analyze/text', data),
  
  analyzeImage: (formData) => 
    api.post('/analyze/image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  
  analyzeMultimodal: (formData) => 
    api.post('/analyze/multimodal', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
}

// Alerts API
export const alertsAPI = {
  getAll: (params) => 
    api.get('/alerts', { params }),
  
  getById: (alertId) => 
    api.get(`/alerts/${alertId}`),
  
  update: (alertId, data) => 
    api.patch(`/alerts/${alertId}`, data),
  
  acknowledge: (alertId) => 
    api.post(`/alerts/${alertId}/acknowledge`),
}

// Campaigns API
export const campaignsAPI = {
  getAll: (params) => 
    api.get('/campaigns', { params }),
  
  getById: (campaignId) => 
    api.get(`/campaigns/${campaignId}`),
  
  getGraph: (campaignId) => 
    api.get(`/campaigns/${campaignId}/graph`),
}

export default api
