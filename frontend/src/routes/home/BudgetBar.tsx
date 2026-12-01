import { lookOf, MONTHLY_REFERENCE_KG } from '../../lib/categories'
import { kgShort } from '../../lib/format'
import type { Summary } from '../../lib/types'

// Barra de presupuesto: cada categoría ocupa su parte y una marca señala la referencia mensual
export function BudgetBar({ summary }: { summary: Summary }) {
  const total = summary.current_month_co2_kg
  const scale = Math.max(total, MONTHLY_REFERENCE_KG) * 1.08
  const parts = summary.by_category.filter((c) => c.co2_kg > 0)
  const left = MONTHLY_REFERENCE_KG - total
  const over = left < 0

  return (
    <div className="budget">
      <div className="budget__track" role="img" aria-label={`${kgShort(total)} de ${kgShort(MONTHLY_REFERENCE_KG)} de referencia`}>
        {parts.map((part) => (
          <span
            key={part.category_id}
            className="budget__part"
            style={{ width: `${(part.co2_kg / scale) * 100}%`, background: lookOf(part.category_name).color }}
            title={`${part.category_name}: ${kgShort(part.co2_kg)}`}
          />
        ))}
        <span className="budget__limit" style={{ left: `${(MONTHLY_REFERENCE_KG / scale) * 100}%` }}>
          <span className="budget__limit-label">Referencia {kgShort(MONTHLY_REFERENCE_KG)}</span>
        </span>
      </div>
      <p className={`budget__verdict${over ? ' budget__verdict--over' : ''}`}>
        {over
          ? `Pasaste la referencia mensual por ${kgShort(-left)}.`
          : `Te quedan ${kgShort(left)} antes de llegar a la referencia mensual.`}
      </p>
      <ul className="budget__legend">
        {summary.by_category.map((c) => (
          <li key={c.category_id}>
            <span style={{ background: lookOf(c.category_name).color }} aria-hidden="true" />
            {c.category_name} {kgShort(c.co2_kg)}
          </li>
        ))}
      </ul>
    </div>
  )
}
