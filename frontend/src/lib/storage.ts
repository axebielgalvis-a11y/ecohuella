import type { User } from './types'

const KEY = 'ecohuella:session'

type Stored = { token: string; user: User }

// El navegador puede bloquear localStorage, en ese caso la sesión vive solo en memoria
export function readSession(): Stored | null {
  try {
    const raw = window.localStorage.getItem(KEY)
    return raw ? (JSON.parse(raw) as Stored) : null
  } catch {
    return null
  }
}

export function writeSession(session: Stored | null): void {
  try {
    if (session) window.localStorage.setItem(KEY, JSON.stringify(session))
    else window.localStorage.removeItem(KEY)
  } catch {
    /* sin almacenamiento disponible */
  }
}
