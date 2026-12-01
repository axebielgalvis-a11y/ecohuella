import axios from 'axios'
import { readSession } from './storage'

const baseURL = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000').replace(/\/$/, '')

export const http = axios.create({ baseURL, timeout: 20000 })

let onUnauthorized: () => void = () => {}

// La sesión registra aquí qué hacer cuando el token vence
export function handleUnauthorized(callback: () => void) {
  onUnauthorized = callback
}

http.interceptors.request.use((config) => {
  const session = readSession()
  if (session) config.headers.Authorization = `Bearer ${session.token}`
  return config
})

http.interceptors.response.use(undefined, (error) => {
  const url: string = error.config?.url ?? ''
  if (error.response?.status === 401 && !url.startsWith('/auth/')) onUnauthorized()
  return Promise.reject(error)
})
