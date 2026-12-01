import { useCallback, useEffect, useState } from 'react'
import { toProblem, type Problem } from '../lib/errors'

type FetchState<T> = {
  data: T | undefined
  problem: Problem | null
  pending: boolean
  waking: boolean
  refresh: () => void
}

// Render gratuito apaga el backend tras un rato sin uso; si no responde se reintenta unas veces
const WAKE_UP_WAITS = [2500, 5000, 10000, 15000, 25000]

export function useFetch<T>(load: () => Promise<T>, keys: readonly unknown[] = []): FetchState<T> {
  const [data, setData] = useState<T>()
  const [problem, setProblem] = useState<Problem | null>(null)
  const [pending, setPending] = useState(true)
  const [waking, setWaking] = useState(false)
  const [version, setVersion] = useState(0)

  // eslint-disable-next-line react-hooks/exhaustive-deps
  const stableLoad = useCallback(load, keys)

  useEffect(() => {
    let alive = true
    let timer: number | undefined

    const attempt = (n: number) => {
      stableLoad().then(
        (result) => {
          if (!alive) return
          setData(result)
          setProblem(null)
          setWaking(false)
          setPending(false)
        },
        (error) => {
          if (!alive) return
          const found = toProblem(error)
          if (found.offline && n < WAKE_UP_WAITS.length) {
            setWaking(true)
            timer = window.setTimeout(() => attempt(n + 1), WAKE_UP_WAITS[n])
            return
          }
          setProblem(found)
          setWaking(false)
          setPending(false)
        },
      )
    }

    setPending(true)
    attempt(0)
    return () => {
      alive = false
      window.clearTimeout(timer)
    }
  }, [stableLoad, version])

  const refresh = useCallback(() => setVersion((v) => v + 1), [])
  return { data, problem, pending, waking, refresh }
}
