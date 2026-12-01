import { useState } from 'react'
import { useFetch } from '../../hooks/useFetch'
import { fetchAllChallenges, fetchAllFactors } from '../../lib/api/admin'
import { fetchCategories } from '../../lib/api/catalog'
import { Loading } from '../../ui/Loading'
import { ChallengesSection } from './ChallengesSection'
import { FactorsSection } from './FactorsSection'

type View = 'factors' | 'challenges'

export function AdminPage() {
  const [view, setView] = useState<View>('factors')
  const state = useFetch(() => Promise.all([fetchCategories(), fetchAllFactors(), fetchAllChallenges()]))

  return (
    <div className="admin">
      <header className="heading">
        <h1>Catálogo</h1>
        <p>Los factores convierten cada actividad en kilos de CO₂. Desactivar uno no cambia los registros que ya existen.</p>
      </header>

      <div className="switcher" role="tablist" aria-label="Qué administrar">
        <button type="button" role="tab" aria-selected={view === 'factors'} onClick={() => setView('factors')}>
          Factores de emisión
        </button>
        <button type="button" role="tab" aria-selected={view === 'challenges'} onClick={() => setView('challenges')}>
          Retos
        </button>
      </div>

      <Loading state={state}>
        {([categories, factors, challenges]) =>
          view === 'factors' ? (
            <FactorsSection categories={categories} factors={factors} reload={state.refresh} />
          ) : (
            <ChallengesSection categories={categories} challenges={challenges} reload={state.refresh} />
          )
        }
      </Loading>
    </div>
  )
}
