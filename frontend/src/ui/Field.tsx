import { useId, type ReactElement, cloneElement } from 'react'

type Props = {
  label: string
  error?: string
  hint?: string
  suffix?: string
  children: ReactElement<Record<string, unknown>>
}

// Conecta etiqueta, ayuda y error con el control que recibe
export function Field({ label, error, hint, suffix, children }: Props) {
  const id = useId()
  const describedBy = error ? `${id}-error` : hint ? `${id}-hint` : undefined
  const control = cloneElement(children, { id, 'aria-invalid': error ? true : undefined, 'aria-describedby': describedBy })

  return (
    <div className={`field${error ? ' field--error' : ''}`}>
      <label htmlFor={id}>{label}</label>
      {suffix ? (
        <div className="field__affix">
          {control}
          <span>{suffix}</span>
        </div>
      ) : (
        control
      )}
      {error ? (
        <p id={`${id}-error`} className="field__message">
          {error}
        </p>
      ) : (
        hint && (
          <p id={`${id}-hint`} className="field__hint">
            {hint}
          </p>
        )
      )}
    </div>
  )
}
