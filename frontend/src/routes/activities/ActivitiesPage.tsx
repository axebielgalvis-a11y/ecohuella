import { useState } from 'react'
import { useFetch } from '../../hooks/useFetch'
import { createActivity, deleteActivity, fetchActivities, PAGE_SIZE, updateActivity } from '../../lib/api/activities'
import { fetchCategories, fetchFactors } from '../../lib/api/catalog'
import { toProblem } from '../../lib/errors'
import { dayTitle, kg } from '../../lib/format'
import type { Activity, ActivityInput } from '../../lib/types'
import { Loading } from '../../ui/Loading'
import { Composer } from './Composer'
import { Journal } from './Journal'

export function ActivitiesPage() {
  const catalog = useFetch(() => Promise.all([fetchCategories(), fetchFactors()]))
  const [page, setPage] = useState(1)
  const [categoryId, setCategoryId] = useState<number | null>(null)
  const list = useFetch(() => fetchActivities(page, categoryId), [page, categoryId])

  const [editing, setEditing] = useState<Activity | null>(null)
  const [saving, setSaving] = useState(false)
  const [serverErrors, setServerErrors] = useState({})
  const [notice, setNotice] = useState<{ good: boolean; text: string } | null>(null)

  const save = async (input: ActivityInput) => {
    setSaving(true)
    setNotice(null)
    try {
      const saved = editing ? await updateActivity(editing.id, input) : await createActivity(input)
      setNotice({
        good: true,
        text: `${editing ? 'Actualizado' : 'Guardado'}: ${saved.factor_name}, ${kg(saved.co2_kg)} de CO₂.`,
      })
      setEditing(null)
      list.refresh()
      return true
    } catch (error) {
      const problem = toProblem(error)
      setServerErrors(problem.fields)
      setNotice({ good: false, text: problem.text })
      return false
    } finally {
      setSaving(false)
    }
  }

  const remove = async (activity: Activity) => {
    const question = `¿Eliminar "${activity.factor_name}" del ${dayTitle(activity.date).toLowerCase()}? No se puede deshacer.`
    if (!window.confirm(question)) return
    try {
      await deleteActivity(activity.id)
      if (editing?.id === activity.id) setEditing(null)
      setNotice({ good: true, text: `Eliminado: ${activity.factor_name}.` })
      if (list.data?.items.length === 1 && page > 1) setPage(page - 1)
      else list.refresh()
    } catch (error) {
      setNotice({ good: false, text: toProblem(error).text })
    }
  }

  return (
    <div className="log">
      <header className="heading">
        <h1>Registro diario</h1>
        <p>Anota lo que hiciste y el sistema calcula su CO₂ con el factor de emisión de cada actividad.</p>
      </header>

      {notice && (
        <p className={`notice ${notice.good ? 'notice--good' : 'notice--bad'}`} role="status">
          {notice.text}
        </p>
      )}

      <Loading state={catalog}>
        {([categories, factors]) => (
          <div className="log__grid">
            <Composer
              categories={categories}
              factors={factors}
              editing={editing}
              saving={saving}
              serverErrors={serverErrors}
              onSave={save}
              onCancel={() => setEditing(null)}
            />

            <section className="log__history">
              <div className="log__toolbar">
                <h2>Historial</h2>
                <label className="select">
                  <span className="sr-only">Filtrar por categoría</span>
                  <select
                    value={categoryId ?? ''}
                    onChange={(e) => {
                      setCategoryId(e.target.value ? Number(e.target.value) : null)
                      setPage(1)
                    }}
                  >
                    <option value="">Todas las categorías</option>
                    {categories.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.name}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <Loading state={list}>
                {(data) =>
                  data.items.length === 0 ? (
                    <p className="empty">
                      {categoryId ? 'No hay registros en esta categoría.' : 'Todavía no tienes registros. Anota el primero con el formulario.'}
                    </p>
                  ) : (
                    <>
                      <Journal
                        items={data.items}
                        editingId={editing?.id ?? null}
                        onEdit={(activity) => {
                          setEditing(activity)
                          setServerErrors({})
                          window.scrollTo({ top: 0, behavior: 'smooth' })
                        }}
                        onDelete={remove}
                      />
                      <nav className="pager" aria-label="Páginas del historial">
                        <button type="button" className="btn btn--quiet" disabled={page === 1} onClick={() => setPage(page - 1)}>
                          Más recientes
                        </button>
                        <span>
                          {page} de {Math.max(1, Math.ceil(data.total / PAGE_SIZE))}
                        </span>
                        <button
                          type="button"
                          className="btn btn--quiet"
                          disabled={page * PAGE_SIZE >= data.total}
                          onClick={() => setPage(page + 1)}
                        >
                          Más antiguos
                        </button>
                      </nav>
                    </>
                  )
                }
              </Loading>
            </section>
          </div>
        )}
      </Loading>
    </div>
  )
}
