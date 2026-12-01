import type { ReactNode } from 'react'

type Props = { value: number; color: string; size?: number; children?: ReactNode }

// Anillo de progreso en SVG, se llena hasta 100 aunque el valor sea mayor
export function Ring({ value, color, size = 72, children }: Props) {
  const stroke = 7
  const radius = (size - stroke) / 2
  const length = 2 * Math.PI * radius
  const filled = Math.min(Math.max(value, 0), 100) / 100

  return (
    <div className="ring" style={{ width: size, height: size }}>
      <svg width={size} height={size} aria-hidden="true">
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="var(--line)" strokeWidth={stroke} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={`${length * filled} ${length}`}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
        />
      </svg>
      <div className="ring__center">{children}</div>
    </div>
  )
}
