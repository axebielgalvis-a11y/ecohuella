type Props = { on: boolean; label: string; onChange: () => void }

// Interruptor accesible para activar o desactivar un elemento del catálogo
export function Toggle({ on, label, onChange }: Props) {
  return (
    <button type="button" role="switch" aria-checked={on} className="toggle" onClick={onChange}>
      <span className="toggle__knob" aria-hidden="true" />
      <span className="sr-only">{label}</span>
      <span className="toggle__text">{on ? 'Activo' : 'Inactivo'}</span>
    </button>
  )
}
