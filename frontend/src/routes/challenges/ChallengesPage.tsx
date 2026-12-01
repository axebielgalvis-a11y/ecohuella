import { useState } from 'react'
import { useFetch } from '../../hooks/useFetch'
import { fetchChallenges, fetchEnrollments, joinChallenge } from '../../lib/api/challenges'
import { lookOf } from '../../lib/categories'
import { toProblem } from '../../lib/errors'
import { daysBetween, kgShort, shortDate, today } from '../../lib/format'
import type { Enrollment } from '../../lib/types'
import { CategoryMark } from '../../ui/CategoryMark'
import { Loading } from '../../ui/Loading'
import { Ring } from '../../ui/Ring'

const STATE_TEXT = { in_progress: 'En curso', completed: 'Cumplido', failed: 'No cumplido' }

function status(enrollment: Enrollment) {
  if (enrollment.status === 'completed') return 'Lo lograste: terminaste por debajo de la meta.'
  if (enrollment.status === 'failed') return 'Superaste la meta de este reto. Puedes volver a intentarlo.'
  const left = daysBetween(today(), enrollment.end_date) + 1
  return left === 1 ? 'Último día del reto.' : `Faltan ${left} días.`
}

function EnrollmentRow({ enrollment }: { enrollment: Enrollment }) {
  const { challenge } = enrollment
  const color =
    enrollment.status === 'failed' ? 'var(--guayacan)' : enrollment.status === 'completed' ? 'var(--musgo)' : lookOf(challenge.category_name).color

  return (
    <li className={`pledge pledge--${enrollment.status}`}>
      <Ring value={enrollment.progress_percentage} color={color}>
        <span className="pledge__pct">{Math.round(enrollment.progress_percentage)}%</span>
      </Ring>
      <div className="pledge__body">
        <p className="pledge__state">{STATE_TEXT[enrollment.status]}</p>
        <h3>{challenge.title}</h3>
        <p>
          {kgShort(enrollment.emitted_co2_kg)} de {kgShort(challenge.max_co2_kg)} permitidos en {challenge.category_name.toLowerCase()}, del{' '}
          {shortDate(enrollment.start_date)} al {shortDate(enrollment.end_date)}.
        </p>
        <p className="pledge__hint">{status(enrollment)}</p>
      </div>
    </li>
  )
}

export function ChallengesPage() {
  const state = useFetch(() => Promise.all([fetchChallenges(), fetchEnrollments()]))
  const [joining, setJoining] = useState<number | null>(null)
  const [notice, setNotice] = useState<{ good: boolean; text: string } | null>(null)

  const join = async (id: number, title: string) => {
    setJoining(id)
    setNotice(null)
    try {
      await joinChallenge(id)
      setNotice({ good: true, text: `Te uniste a "${title}". El progreso se calcula con lo que registres desde hoy.` })
      state.refresh()
    } catch (error) {
      setNotice({ good: false, text: toProblem(error).text })
    } finally {
      setJoining(null)
    }
  }

  return (
    <div className="challenges">
      <header className="heading">
        <h1>Retos</h1>
        <p>Cada reto pone un tope de CO₂ en una categoría durante unos días. Si no lo pasas, lo cumples.</p>
      </header>

      {notice && (
        <p className={`notice ${notice.good ? 'notice--good' : 'notice--bad'}`} role="status">
          {notice.text}
        </p>
      )}

      <Loading state={state}>
        {([available, mine]) => {
          const active = new Set(mine.filter((m) => m.status === 'in_progress').map((m) => m.challenge.id))
          return (
            <div className="challenges__grid">
              <section>
                <h2 className="subheading">Tus retos</h2>
                {mine.length === 0 ? (
                  <p className="empty">Aún no te has unido a ningún reto. Elige uno de la lista.</p>
                ) : (
                  <ul className="pledges">
                    {mine.map((enrollment) => (
                      <EnrollmentRow key={enrollment.id} enrollment={enrollment} />
                    ))}
                  </ul>
                )}
              </section>

              <section>
                <h2 className="subheading">Para unirte</h2>
                <ul className="offers">
                  {available.map((c) => (
                    <li key={c.id} className="offer">
                      <CategoryMark name={c.category_name} size={44} />
                      <div className="offer__body">
                        <h3>{c.title}</h3>
                        <p>{c.description}</p>
                        <p className="offer__terms">
                          Tope de {kgShort(c.max_co2_kg)} durante {c.duration_days} días
                        </p>
                      </div>
                      <button
                        type="button"
                        className="btn btn--solid"
                        disabled={active.has(c.id) || joining === c.id}
                        onClick={() => join(c.id, c.title)}
                      >
                        {active.has(c.id) ? 'Ya participas' : joining === c.id ? 'Uniéndote…' : 'Unirme'}
                      </button>
                    </li>
                  ))}
                </ul>
              </section>
            </div>
          )
        }}
      </Loading>
    </div>
  )
}
