import axios from 'axios';

const API_URL = process.env.REACT_APP_BACKEND_URL + '/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor to add token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const auth = {
  register: (data) => api.post('/auth/register', data),
  loginCitizen: (data) => api.post('/auth/login/citizen', data),
  loginAdmin: (data) => api.post('/auth/login/admin', data),
};

export const complaints = {
  create: (data) => api.post('/complaints', data),
  list: () => api.get('/complaints'),
  update: (id, data) => api.patch(`/complaints/${id}`, data),
};

export const chatbot = {
  query: (data) => api.post('/chatbot/query', data),
};

export default api;
