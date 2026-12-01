// Trazos propios en una cuadrícula de 24 px, línea de 1.75
const SHAPES = {
  leaf: 'M6 18c-1-6 3-12 13-13 0 9-5 14-11 13 M6 18c2-4 5-7 9-9',
  home: 'M4 11l8-6 8 6 M6 10v9h12v-9 M10 19v-5h4v5',
  list: 'M9 7h11 M9 12h11 M9 17h11 M4.5 7h.5 M4.5 12h.5 M4.5 17h.5',
  flag: 'M6 21V4 M6 4h11l-2 4 2 4H6',
  sliders: 'M4 7h9 M17 7h3 M4 17h3 M11 17h9 M15 5v4 M9 15v4',
  logout: 'M14 5h5v14h-5 M10 8l-4 4 4 4 M6 12h10',
  plus: 'M12 5v14 M5 12h14',
  pencil: 'M5 19l1-4L16 5l3 3L9 18l-4 1z',
  trash: 'M5 7h14 M9 7V5h6v2 M7 7l1 12h8l1-12',
  check: 'M5 12.5l4.5 4.5L19 7',
  x: 'M6 6l12 12 M18 6L6 18',
  down: 'M12 5v14 M6 13l6 6 6-6',
  up: 'M12 19V5 M6 11l6-6 6 6',
  bus: 'M6 4h12v12H6z M6 11h12 M8 19v-3 M16 19v-3 M9 14h.5 M14.5 14h.5',
  bolt: 'M13 3L5 14h6l-1 7 8-11h-6l1-7z',
  bowl: 'M4 11h16a8 8 0 01-16 0z M9 7c0-1 1-1 1-2 M13 7c0-1 1-1 1-2',
  bin: 'M5 7h14 M7 7l1 13h8l1-13 M10 4h4',
  sprout: 'M12 20v-8 M12 12c0-4-3-6-7-6 0 4 3 6 7 6z M12 14c0-3 2-5 6-5 0 3-2 5-6 5z',
}

export type IconName = keyof typeof SHAPES

export function Icon({ name, size = 20, label }: { name: IconName; size?: number; label?: string }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.75}
      strokeLinecap="round"
      strokeLinejoin="round"
      role={label ? 'img' : undefined}
      aria-label={label}
      aria-hidden={label ? undefined : true}
    >
      <path d={SHAPES[name]} />
    </svg>
  )
}
