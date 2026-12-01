import { useState, type FormEvent } from 'react'
import { saveFactor, type FactorInput } from '../../lib/api/admin'
import { num, parseDecimal } from '../../lib/format'
import type { Category, Factor } from '../../lib/types'
import { CategoryMark } from '../../ui/CategoryMark'
import { Field } from '../../ui/Field'
import { Icon } from '../../ui/Icon'
import { Toggle } from './Toggle'
import { useSaver } from './useSaver'

const BLANK = { category_id: '', name: '', unit: '', kg_co2_per_unit: '', source: '' }

type Props = { categories: Category[]; factors: Factor[]; reload: () => void }

export function FactorsSection({ categories, factors, reload }: Props) {
  const [form, setForm] = useState(BLANK)
  const [editing, setEditing] = useState<Factor | null>(null)
  const { busy, message, fields, save } = useSaver(reload)
  const set = (key: keyof typeof BLANK) => (value: string) => setForm((f) => ({ ...f, [key]: value }))

  const toInput = (active: boolean): FactorInput => ({
    category_id: Number(form.category_id),
    name: form.name.trim(),
    unit: form.unit.trim(),
    kg_co2_per_unit: parseDecimal(form.kg_co2_per_unit),
    source: form.source.trim(),
    active,
  })

  const startEdit = (factor: Factor) => {
    setEditing(factor)
    setForm({
      category_id: String(factor.category_id),
      name: factor.name,
      unit: factor.unit,
      kg_co2_per_unit: String(factor.kg_co2_per_unit).replace('.', ','),
      source: factor.source,
    })
  }

  const reset = () => {
    setEditing(null)
    setForm(BLANK)
  }

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    if (await save(() => saveFactor(toInput(editing?.active ?? true), editing?.id))) reset()
  }

  return (
    <div className="admin__layout">
      <form className="admin__form" onSubmit={submit} noValidate>
        <h2>{editing ? `Editar ${editing.name}` : 'Agregar factor de emisión'}</h2>
        {message && <p className="notice notice--bad">{message}</p>}
        <Field label="Categoría" error={fields.category_id}>
          <select value={form.category_id} onChange={(e) => set('category_id')(e.target.value)}>
            <option value="">Elige una</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Nombre de la actividad" error={fields.name}>
          <input value={form.name} onChange={(e) => set('name')(e.target.value)} placeholder="Avión" />
        </Field>
        <div className="admin__pair">
          <Field label="Unidad" error={fields.unit}>
            <input value={form.unit} onChange={(e) => set('unit')(e.target.value)} placeholder="km" />
          </Field>
          <Field label="kg de CO₂ por unidad" error={fields.kg_co2_per_unit}>
            <input inputMode="decimal" value={form.kg_co2_per_unit} onChange={(e) => set('kg_co2_per_unit')(e.target.value)} placeholder="0,25" />
          </Field>
        </div>
        <Field label="Fuente del dato" error={fields.source}>
          <input value={form.source} onChange={(e) => set('source')(e.target.value)} placeholder="IPCC" />
        </Field>
        <div className="admin__actions">
          {editing && (
            <button type="button" className="btn btn--quiet" onClick={reset}>
              Cancelar
            </button>
          )}
          <button type="submit" className="btn btn--solid" disabled={busy}>
            {busy ? 'Guardando…' : editing ? 'Guardar cambios' : 'Agregar factor'}
          </button>
        </div>
      </form>

      <ul className="catalog">
        {factors.map((f) => (
          <li key={f.id} className={f.active ? 'catalog__item' : 'catalog__item catalog__item--off'}>
            <CategoryMark name={f.category_name} size={34} />
            <div className="catalog__text">
              <p className="catalog__name">{f.name}</p>
              <p className="catalog__meta">
                {num(f.kg_co2_per_unit)} kg por {f.unit}, {f.source}
              </p>
            </div>
            <Toggle
              on={f.active}
              label={`${f.active ? 'Desactivar' : 'Activar'} ${f.name}`}
              onChange={() => save(() => saveFactor({ ...f, active: !f.active }, f.id))}
            />
            <button type="button" className="icon-button" onClick={() => startEdit(f)}>
              <Icon name="pencil" size={17} />
              <span className="sr-only">Editar {f.name}</span>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
