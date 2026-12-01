import { useState, type FormEvent } from 'react'
import { saveChallenge, type ChallengeInput } from '../../lib/api/admin'
import { kgShort, parseDecimal } from '../../lib/format'
import type { Category, Challenge } from '../../lib/types'
import { CategoryMark } from '../../ui/CategoryMark'
import { Field } from '../../ui/Field'
import { Icon } from '../../ui/Icon'
import { Toggle } from './Toggle'
import { useSaver } from './useSaver'

const BLANK = { title: '', description: '', category_id: '', max_co2_kg: '', duration_days: '' }

type Props = { categories: Category[]; challenges: Challenge[]; reload: () => void }

export function ChallengesSection({ categories, challenges, reload }: Props) {
  const [form, setForm] = useState(BLANK)
  const [editing, setEditing] = useState<Challenge | null>(null)
  const { busy, message, fields, save } = useSaver(reload)
  const set = (key: keyof typeof BLANK) => (value: string) => setForm((f) => ({ ...f, [key]: value }))

  const toInput = (active: boolean): ChallengeInput => ({
    title: form.title.trim(),
    description: form.description.trim(),
    category_id: Number(form.category_id),
    max_co2_kg: parseDecimal(form.max_co2_kg),
    duration_days: Number(form.duration_days),
    active,
  })

  const startEdit = (c: Challenge) => {
    setEditing(c)
    setForm({
      title: c.title,
      description: c.description,
      category_id: String(c.category_id),
      max_co2_kg: String(c.max_co2_kg).replace('.', ','),
      duration_days: String(c.duration_days),
    })
  }

  const reset = () => {
    setEditing(null)
    setForm(BLANK)
  }

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    if (await save(() => saveChallenge(toInput(editing?.active ?? true), editing?.id))) reset()
  }

  return (
    <div className="admin__layout">
      <form className="admin__form" onSubmit={submit} noValidate>
        <h2>{editing ? `Editar ${editing.title}` : 'Crear reto'}</h2>
        {message && <p className="notice notice--bad">{message}</p>}
        <Field label="Título" error={fields.title}>
          <input value={form.title} onChange={(e) => set('title')(e.target.value)} />
        </Field>
        <Field label="Descripción" error={fields.description}>
          <textarea rows={3} value={form.description} onChange={(e) => set('description')(e.target.value)} />
        </Field>
        <Field label="Categoría que se mide" error={fields.category_id}>
          <select value={form.category_id} onChange={(e) => set('category_id')(e.target.value)}>
            <option value="">Elige una</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </Field>
        <div className="admin__pair">
          <Field label="Tope de CO₂" suffix="kg" error={fields.max_co2_kg}>
            <input inputMode="decimal" value={form.max_co2_kg} onChange={(e) => set('max_co2_kg')(e.target.value)} />
          </Field>
          <Field label="Duración" suffix="días" error={fields.duration_days}>
            <input inputMode="numeric" value={form.duration_days} onChange={(e) => set('duration_days')(e.target.value)} />
          </Field>
        </div>
        <div className="admin__actions">
          {editing && (
            <button type="button" className="btn btn--quiet" onClick={reset}>
              Cancelar
            </button>
          )}
          <button type="submit" className="btn btn--solid" disabled={busy}>
            {busy ? 'Guardando…' : editing ? 'Guardar cambios' : 'Crear reto'}
          </button>
        </div>
      </form>

      <ul className="catalog">
        {challenges.map((c) => (
          <li key={c.id} className={c.active ? 'catalog__item' : 'catalog__item catalog__item--off'}>
            <CategoryMark name={c.category_name} size={34} />
            <div className="catalog__text">
              <p className="catalog__name">{c.title}</p>
              <p className="catalog__meta">
                Tope {kgShort(c.max_co2_kg)} en {c.duration_days} días
              </p>
            </div>
            <Toggle
              on={c.active}
              label={`${c.active ? 'Desactivar' : 'Activar'} ${c.title}`}
              onChange={() => save(() => saveChallenge({ ...c, active: !c.active }, c.id))}
            />
            <button type="button" className="icon-button" onClick={() => startEdit(c)}>
              <Icon name="pencil" size={17} />
              <span className="sr-only">Editar {c.title}</span>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
