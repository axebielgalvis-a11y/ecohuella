import { http } from '../http'
import type { User } from '../types'

export async function login(email: string, password: string) {
  const { data } = await http.post<{ access_token: string; user: User }>('/auth/login', { email, password })
  return data
}

export async function register(name: string, email: string, password: string) {
  const { data } = await http.post<User>('/auth/register', { name, email, password })
  return data
}
