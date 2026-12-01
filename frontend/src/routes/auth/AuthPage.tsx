import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { toProblem } from '../../lib/errors'
import { useSession } from '../../lib/session'
import { Field } from '../../ui/Field'
import { Icon } from '../../ui/Icon'

type Mode = 'login' | 'register'
type Errors = Partial<Record<'name' | 'email' | 'password', string>>

const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/

function check(mode: Mode, name: string, email: string, password: string): Errors {
  const errors: Errors = {}
  if (mode === 'register' && (name.trim().length < 2 || name.trim().length > 100)) {
    errors.name = 'Escribe tu nombre, entre 2 y 100 caracteres'
  }
  if (!EMAIL.test(email.trim())) errors.email = 'Escribe un correo con el formato nombre@dominio.com'
  if (mode === 'register' && (password.length < 8 || password.length > 72)) {
    errors.password = 'Usa entre 8 y 72 caracteres'
  }
  if (mode === 'login' && !password) errors.password = 'Escribe tu contraseña'
  return errors
}

export function AuthPage({ mode }: { mode: Mode }) {
  const { signIn, signUp } = useSession()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState<Errors>({})
  const [message, setMessage] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const isRegister = mode === 'register'

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setMessage(null)
    const found = check(mode, name, email, password)
    setErrors(found)
    if (Object.keys(found).length) return
    setBusy(true)
    try {
      if (isRegister) await signUp(name.trim(), email.trim(), password)
      else await signIn(email.trim(), password)
    } catch (error) {
      const problem = toProblem(error)
      setErrors(problem.fields as Errors)
      setMessage(problem.text)
      setBusy(false)
    }
  }

  return (
    <div className="auth">
      <div className="auth__story">
        <p className="wordmark wordmark--light">
          <Icon name="leaf" size={26} />
          EcoHuella
        </p>
        <h1 className="auth__title">Cada trayecto, cada comida y cada bombillo dejan una huella en kilos de CO₂.</h1>
        <p className="auth__lede">
          Anota lo que haces en el día y EcoHuella te muestra cuánto suma, qué pesa más y cómo reducirlo.
        </p>
      </div>

      <form className="auth__form" onSubmit={submit} noValidate>
        <h2>{isRegister ? 'Crea tu cuenta' : 'Entra a tu cuenta'}</h2>
        {message && (
          <p className="notice notice--bad" role="alert">
            {message}
          </p>
        )}
        {isRegister && (
          <Field label="Nombre" error={errors.name}>
            <input value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" />
          </Field>
        )}
        <Field label="Correo" error={errors.email}>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" />
        </Field>
        <Field label="Contraseña" error={errors.password} hint={isRegister ? 'Mínimo 8 caracteres' : undefined}>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete={isRegister ? 'new-password' : 'current-password'}
          />
        </Field>
        <button type="submit" className="btn btn--solid btn--wide" disabled={busy}>
          {busy ? (isRegister ? 'Creando cuenta…' : 'Entrando…') : isRegister ? 'Crear cuenta' : 'Entrar'}
        </button>
        <p className="auth__switch">
          {isRegister ? '¿Ya tienes cuenta? ' : '¿Primera vez aquí? '}
          <Link to={isRegister ? '/entrar' : '/crear-cuenta'}>{isRegister ? 'Entra' : 'Crea una cuenta'}</Link>
        </p>
      </form>
    </div>
  )
}
