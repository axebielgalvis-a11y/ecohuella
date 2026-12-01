import { Link } from 'react-router-dom'
import { useFetch } from '../../hooks/useFetch'
import { fetchSummary } from '../../lib/api/stats'
import { kgShort, monthName, pct } from '../../lib/format'
import { useSession } from '../../lib/session'
import type { Summary } from '../../lib/types'
import { Icon } from '../../ui/Icon'
import { Loading } from '../../ui/Loading'
import { BudgetBar } from './BudgetBar'
import { CategoryRanking } from './CategoryRanking'
import { MonthlyTrend } from './MonthlyTrend'

function comparison(summary: Summary) {
  if (summary.change_percentage === null) return 'Aún no hay datos del mes pasado para comparar.'
  const previous = monthName(summary.by_month[summary.by_month.length - 2].month)
  const change = summary.change_percentage
  if (change === 0) return `Igual que en ${previous}.`
  return `${pct(change)} ${change < 0 ? 'menos' : 'más'} que en todo ${previous} (${kgShort(summary.previous_month_co2_kg)}).`
}

export function HomePage() {
  const { user } = useSession()
  const summary = useFetch(fetchSummary)
  const firstName = user?.name.split(' ')[0] ?? ''

  return (
    <Loading state={summary}>
      {(data) => (
        <>
          <section className="hero">
            <p className="hero__hello">Hola, {firstName}.</p>
            <h1 className="hero__figure">
              Este mes llevas <span className="hero__number">{kgShort(data.current_month_co2_kg)}</span> de CO₂.
            </h1>
            <p className="hero__compare">
              {data.change_percentage !== null && (
                <Icon name={data.change_percentage <= 0 ? 'down' : 'up'} size={18} />
              )}
              {comparison(data)} {data.activity_count} registros en el mes.
            </p>
            <BudgetBar summary={data} />
            <Link to="/registro" className="btn btn--accent">
              <Icon name="plus" size={18} />
              Anotar una actividad
            </Link>
          </section>

          <div className="split">
            <MonthlyTrend months={data.by_month} />
            <CategoryRanking categories={data.by_category} total={data.total_co2_kg} />
          </div>

          <section className="ideas">
            <h2>
              {data.top_category
                ? `Ideas para bajar tu huella en ${data.top_category.toLowerCase()}`
                : 'Empieza por aquí'}
            </h2>
            <ul>
              {data.recommendations.map((tip) => (
                <li key={tip}>
                  <Icon name="sprout" size={22} />
                  <span>{tip}</span>
                </li>
              ))}
            </ul>
          </section>
        </>
      )}
    </Loading>
  )
}
