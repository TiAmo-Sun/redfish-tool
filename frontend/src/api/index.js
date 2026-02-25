import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000
})

export const testQuery = (data, useMock = false) => {
  const endpoint = useMock ? '/mock/test' : '/test'
  return api.post(endpoint, data)
}

export const batchQuery = (data, useMock = false) => {
  const endpoint = useMock ? '/mock/batch' : '/batch'
  return api.post(endpoint, data)
}

export const exportScript = (data) => api.post('/export', data, { responseType: 'blob' })

export default api
