import { isAxiosError } from 'axios'

export type Problem = {
  text: string
  fields: Record<string, string>
  offline: boolean
}

const OFFLINE = 'El servidor no responde. Revisa que el backend esté encendido e intenta otra vez.'
const UNKNOWN = 'Algo falló al procesar la solicitud. Intenta otra vez.'

// Traduce cualquier error de la API a un mensaje para la persona, sin detalles técnicos
export function toProblem(error: unknown): Problem {
  if (!isAxiosError(error)) return { text: UNKNOWN, fields: {}, offline: false }
  const response = error.response
  if (!response) return { text: OFFLINE, fields: {}, offline: true }
  const body = (response.data ?? {}) as { message?: string; errors?: Record<string, string> }
  const offline = [502, 503, 504].includes(response.status)
  return { text: body.message ?? (offline ? OFFLINE : UNKNOWN), fields: body.errors ?? {}, offline }
}
