import { dayTitle, kg, kgShort, num } from '../../lib/format'
import type { Activity } from '../../lib/types'
import { CategoryMark } from '../../ui/CategoryMark'
import { Icon } from '../../ui/Icon'

type Props = {
  items: Activity[]
  editingId: number | null
  onEdit: (activity: Activity) => void
  onDelete: (activity: Activity) => void
}

// Historial agrupado por día, con el total de cada día
export function Journal({ items, editingId, onEdit, onDelete }: Props) {
  const days = new Map<string, Activity[]>()
  for (const item of items) days.set(item.date, [...(days.get(item.date) ?? []), item])

  return (
    <div className="journal">
      {[...days.entries()].map(([date, entries]) => (
        <section key={date} className="journal__day">
          <header>
            <h3>{dayTitle(date)}</h3>
            <span>{kgShort(entries.reduce((sum, a) => sum + a.co2_kg, 0))}</span>
          </header>
          <ul>
            {entries.map((a) => (
              <li key={a.id} className={a.id === editingId ? 'entry entry--editing' : 'entry'}>
                <CategoryMark name={a.category_name} />
                <div className="entry__text">
                  <p>
                    {a.factor_name}, {num(a.quantity)} {a.unit}
                  </p>
                  {a.note && <p className="entry__note">{a.note}</p>}
                </div>
                <strong className="entry__co2">{kg(a.co2_kg)}</strong>
                <div className="entry__tools">
                  <button type="button" onClick={() => onEdit(a)}>
                    <Icon name="pencil" size={17} />
                    <span className="sr-only">Editar {a.factor_name}</span>
                  </button>
                  <button type="button" onClick={() => onDelete(a)}>
                    <Icon name="trash" size={17} />
                    <span className="sr-only">Eliminar {a.factor_name}</span>
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  )
}
