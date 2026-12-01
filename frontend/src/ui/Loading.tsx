import type { ReactNode } from 'react'
import type { Problem } from '../lib/errors'

type Props<T> = {
  state: { data: T | undefined; problem: Problem | null; pending: boolean; waking: boolean; refresh: () => void }
  children: (data: T) => ReactNode
}

// Envuelve cualquier consulta: mientras carga, si falla o cuando ya hay datos
export function Loading<T>({ state, children }: Props<T>) {
  if (state.problem && state.data === undefined) {
    return (
      <div className="notice notice--bad" role="alert">
        <p>{state.problem.text}</p>
        <button type="button" className="btn btn--quiet" onClick={state.refresh}>
          Intentar otra vez
        </button>
      </div>
    )
  }
  if (state.data === undefined) {
    return (
      <div className="waiting" role="status">
        <span className="waiting__dot" aria-hidden="true" />
        <p>{state.waking ? 'Despertando el servidor, puede tardar hasta un minuto…' : 'Cargando…'}</p>
      </div>
    )
  }
  return <>{children(state.data)}</>
}
