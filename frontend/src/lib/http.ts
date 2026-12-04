import axios from 'axios'
import { readSession } from './storage'

// URL base de la API: usa la variable de entorno VITE_API_URL o localhost por defecto,
// eliminando cualquier barra diagonal final para evitar rutas duplicadas (ej. //auth)
const baseURL = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000').replace(/\/$/, '')

// Instancia preconfigurada de Axios con la URL base y un tiempo máximo de espera de 20 segundos
export const http = axios.create({ baseURL, timeout: 20000 })

// Callback que se ejecutará cuando el backend responda con error de autenticación (401)
let onUnauthorized: () => void = () => {}

/**
 * Permite que el módulo de sesión registre la acción a realizar
 * (por ejemplo, cerrar sesión o redirigir al login) cuando el token vence.
 */
export function handleUnauthorized(callback: () => void) {
  onUnauthorized = callback
}

// Interceptor de peticiones salientes: adjunta automáticamente el token JWT
// en la cabecera Authorization si existe una sesión activa almacenada
http.interceptors.request.use((config) => {
  const session = readSession()
  if (session) config.headers.Authorization = `Bearer ${session.token}`
  return config
})

// Interceptor de respuestas con error: detecta respuestas 401 (No autorizado)
// fuera de las rutas de autenticación (/auth/) para disparar el cierre de sesión
http.interceptors.response.use(undefined, (error) => {
  const url: string = error.config?.url ?? ''
  if (error.response?.status === 401 && !url.startsWith('/auth/')) onUnauthorized()
  return Promise.reject(error)
})