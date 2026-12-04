import { isAxiosError } from 'axios'

// Estructura estandarizada para representar errores de la API en la interfaz de usuario
export type Problem = {
  // Mensaje principal legible para el usuario
  text: string
  // Mapa de errores específicos por campo (útil para validaciones en formularios)
  fields: Record<string, string>
  // Indica si el fallo se debe a que el servidor está caído o inaccesible
  offline: boolean
}

// Mensajes predeterminados cuando el servidor no responde o ocurre un fallo inesperado
const OFFLINE = 'El servidor no responde. Revisa que el backend esté encendido e intenta otra vez.'
const UNKNOWN = 'Algo falló al procesar la solicitud. Intenta otra vez.'

/**
 * Normaliza cualquier excepción o error proveniente de Axios en un objeto `Problem`
 * amigable para mostrar en pantalla, ocultando detalles técnicos internos.
 */
export function toProblem(error: unknown): Problem {
  // Si el error no proviene de Axios (ej. un fallo de ejecución en JavaScript), devuelve el mensaje genérico
  if (!isAxiosError(error)) return { text: UNKNOWN, fields: {}, offline: false }

  const response = error.response

  // Si no hay objeto de respuesta, significa que no hubo conexión con el servidor (red caída o backend apagado)
  if (!response) return { text: OFFLINE, fields: {}, offline: true }

  // Extrae el mensaje general y los errores por campo desde el cuerpo de la respuesta del backend
  const body = (response.data ?? {}) as { message?: string; errors?: Record<string, string> }

  // Considera los códigos HTTP 502, 503 y 504 como indisponibilidad temporal del servidor
  const offline = [502, 503, 504].includes(response.status)

  return {
    text: body.message ?? (offline ? OFFLINE : UNKNOWN),
    fields: body.errors ?? {},
    offline,
  }
}