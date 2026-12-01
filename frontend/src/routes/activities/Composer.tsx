import type React from 'react'
import { useEffect, useState, type FormEvent } from 'react'
import { lookOf } from '../../lib/categories'
import { kg, num, parseDecimal, today } from '../../lib/format'
import type { Activity, ActivityInput, Category, Factor } from '../../lib/types'
import { Field } from '../../ui/Field'
import { Icon } from '../../ui/Icon'

type Errors = Partial<Record<'factor_id' | 'quantity' | 'date' | 'note', string>>

type Props = {
  categories: Category[]
  factors: Factor[]
  editing: Activity | null
  saving: boolean
  serverErrors: Errors
  onSave: (input: ActivityInput) => Promise<boolean>
  onCancel: () => void
}

// Mismas reglas que el backend (RN-02); la validación del backend es la que decide
function check(factorId: number | null, quantity: string, date: string, note: string): Errors {
  const errors: Errors = {}
  if (!factorId) errors.factor_id = 'Elige qué hiciste'
  const value = parseDecimal(quantity)
  if (!quantity.trim() || Number.isNaN(value) || value <= 0 || value >= 100000) {
    errors.quantity = 'Escribe una cantidad mayor que 0 y menor que 100.000'
  }
  if (!date) errors.date = 'Elige la fecha'
  else if (date > today()) errors.date = 'La fecha no puede ser posterior a hoy'
  if (note.length > 255) errors.note = 'Máximo 255 caracteres'
  return errors
}

export function Composer({ categories, factors, editing, saving, serverErrors, onSave, onCancel }: Props) {
  const [categoryId, setCategoryId] = useState<number | null>(null)
  const [factorId, setFactorId] = useState<number | null>(null)
  const [quantity, setQuantity] = useState('')
  const [date, setDate] = useState(today())
  const [note, setNote] = useState('')
  const [errors, setErrors] = useState<Errors>({})

  useEffect(() => {
    setErrors({})
    if (editing) {
      setCategoryId(editing.category_id)
      setFactorId(editing.factor_id)
      setQuantity(String(editing.quantity).replace('.', ','))
      setDate(editing.date)
      setNote(editing.note ?? '')
    } else {
      setFactorId(null)
      setQuantity('')
      setNote('')
    }
  }, [editing])

  useEffect(() => setErrors((current) => ({ ...current, ...serverErrors })), [serverErrors])

  const options = factors.filter((f) => f.category_id === categoryId)
  // Al editar, el factor original puede estar inactivo; se muestra igual para no perderlo
  if (editing && editing.category_id === categoryId && !options.some((f) => f.id === editing.factor_id)) {
    options.push({
      id: editing.factor_id,
      category_id: editing.category_id,
      category_name: editing.category_name,
      name: `${editing.factor_name} (ya no disponible)`,
      unit: editing.unit,
      kg_co2_per_unit: editing.co2_kg / editing.quantity,
      source: '',
      active: false,
    })
  }
  const factor = options.find((f) => f.id === factorId)
  const value = parseDecimal(quantity)
  const estimate = factor && value > 0 ? value * factor.kg_co2_per_unit : null

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    const found = check(factorId, quantity, date, note)
    setErrors(found)
    if (Object.keys(found).length) return
    const saved = await onSave({
      factor_id: factorId!,
      quantity: Math.round(value * 100) / 100,
      date,
      note: note.trim() || null,
    })
    if (saved && !editing) {
      setQuantity('')
      setNote('')
    }
  }

  return (
    <form className="composer" onSubmit={submit} noValidate>
      <h2 className="composer__title">{editing ? 'Corrige el registro' : '¿Qué hiciste hoy?'}</h2>

      <fieldset className="tiles">
        <legend>Categoría</legend>
        {categories.map((c) => {
          const look = lookOf(c.name)
          const selected = c.id === categoryId
          return (
            <button
              key={c.id}
              type="button"
              className="tile"
              aria-pressed={selected}
              style={{ '--tile': look.color } as React.CSSProperties}
              onClick={() => {
                setCategoryId(c.id)
                if (!selected) setFactorId(null)
              }}
            >
              <Icon name={look.icon} size={26} />
              <span>{c.name}</span>
            </button>
          )
        })}
      </fieldset>

      {categoryId && (
        <fieldset className="choices">
          <legend>{lookOf(categories.find((c) => c.id === categoryId)?.name ?? '').verb}…</legend>
          <div className="choices__list">
            {options.map((f) => (
              <button
                key={f.id}
                type="button"
                className="choice"
                aria-pressed={f.id === factorId}
                onClick={() => setFactorId(f.id)}
              >
                {f.name}
              </button>
            ))}
          </div>
          {errors.factor_id && <p className="field__message">{errors.factor_id}</p>}
        </fieldset>
      )}
      {!categoryId && errors.factor_id && <p className="field__message">{errors.factor_id}</p>}

      <div className="composer__row">
        <Field
          label="Cantidad"
          error={errors.quantity}
          suffix={factor?.unit}
          hint={factor ? `${num(factor.kg_co2_per_unit)} kg de CO₂ por ${factor.unit}` : undefined}
        >
          <input inputMode="decimal" value={quantity} onChange={(e) => setQuantity(e.target.value)} placeholder="0" />
        </Field>
        <Field label="Fecha" error={errors.date}>
          <input type="date" max={today()} value={date} onChange={(e) => setDate(e.target.value)} />
        </Field>
      </div>

      <Field label="Nota, si quieres" error={errors.note}>
        <input value={note} maxLength={255} onChange={(e) => setNote(e.target.value)} placeholder="Ida a la universidad" />
      </Field>

      <div className="composer__footer">
        <p className="estimate" aria-live="polite">
          {estimate === null ? 'Elige actividad y cantidad para ver el cálculo' : <>Esto suma <strong>{kg(estimate)}</strong> de CO₂</>}
        </p>
        <div className="composer__actions">
          {editing && (
            <button type="button" className="btn btn--quiet" onClick={onCancel}>
              Cancelar
            </button>
          )}
          <button type="submit" className="btn btn--solid" disabled={saving}>
            <Icon name="check" size={18} />
            {saving ? 'Guardando…' : editing ? 'Guardar cambios' : 'Guardar registro'}
          </button>
        </div>
      </div>
    </form>
  )
}
