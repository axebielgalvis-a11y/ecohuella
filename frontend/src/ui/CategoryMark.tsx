import { lookOf } from '../lib/categories'
import { Icon } from './Icon'

// Ícono de la categoría sobre un círculo de su color, siempre acompañado del nombre en texto cerca
export function CategoryMark({ name, size = 36 }: { name: string; size?: number }) {
  const look = lookOf(name)
  return (
    <span className="mark" style={{ width: size, height: size, color: look.color, background: `${look.color}1f` }}>
      <Icon name={look.icon} size={Math.round(size * 0.55)} />
    </span>
  )
}
