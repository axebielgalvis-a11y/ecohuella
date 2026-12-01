import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { login as loginRequest, register as registerRequest } from './api/auth'
import { handleUnauthorized } from './http'
import { readSession, writeSession } from './storage'
import type { User } from './types'

type SessionValue = {
  user: User | null
  signIn: (email: string, password: string) => Promise<void>
  signUp: (name: string, email: string, password: string) => Promise<void>
  signOut: () => void
}

const SessionContext = createContext<SessionValue | null>(null)

export function SessionProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(() => readSession()?.user ?? null)

  const signOut = () => {
    writeSession(null)
    setUser(null)
  }

  const signIn = async (email: string, password: string) => {
    const session = await loginRequest(email, password)
    writeSession({ token: session.access_token, user: session.user })
    setUser(session.user)
  }

  const signUp = async (name: string, email: string, password: string) => {
    await registerRequest(name, email, password)
    await signIn(email, password)
  }

  useEffect(() => handleUnauthorized(signOut), [])

  return <SessionContext.Provider value={{ user, signIn, signUp, signOut }}>{children}</SessionContext.Provider>
}

export function useSession(): SessionValue {
  const value = useContext(SessionContext)
  if (!value) throw new Error('useSession necesita SessionProvider')
  return value
}
