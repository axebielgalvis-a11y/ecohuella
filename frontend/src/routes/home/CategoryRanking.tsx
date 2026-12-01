import { lookOf } from '../../lib/categories'
import { kgShort } from '../../lib/format'
import type { Summary } from '../../lib/types'
import { CategoryMark } from '../../ui/CategoryMark'

export function CategoryRanking({ categories, total }: { categories: Summary['by_category']; total: number }) {
  const sorted = [...categories].sort((a, b) => b.co2_kg - a.co2_kg)
  const max = sorted[0]?.co2_kg || 1

  return (
    <section className="panel">
      <h2 className="panel__title">Qué pesa más</h2>
      <p className="panel__note">Ordenado de mayor a menor este mes.</p>
      <ol className="ranking">
        {sorted.map((c) => (
          <li key={c.category_id}>
            <CategoryMark name={c.category_name} size={34} />
            <div className="ranking__body">
              <div className="ranking__row">
                <span>{c.category_name}</span>
                <strong>{kgShort(c.co2_kg)}</strong>
              </div>
              <div className="ranking__bar">
                <span style={{ width: `${(c.co2_kg / max) * 100}%`, background: lookOf(c.category_name).color }} />
              </div>
              <span className="ranking__share">
                {total > 0 ? `${Math.round((c.co2_kg * 100) / total)}% del total` : 'Sin registros'}
              </span>
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}
