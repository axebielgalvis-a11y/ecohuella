const decimals = (max: number) => new Intl.NumberFormat('es-CO', { maximumFractionDigits: max })
const one = decimals(1)
const two = decimals(2)
const four = decimals(4)

export const kg = (value: number) => `${two.format(value)} kg`
export const kgShort = (value: number) => `${one.format(value)} kg`
export const num = (value: number) => four.format(value)
export const pct = (value: number) => `${one.format(Math.abs(value))}%`

const dayFmt = new Intl.DateTimeFormat('es-CO', { weekday: 'long', day: 'numeric', month: 'long' })
const shortFmt = new Intl.DateTimeFormat('es-CO', { day: 'numeric', month: 'short' })
const monthFmt = new Intl.DateTimeFormat('es-CO', { month: 'short' })
const monthLongFmt = new Intl.DateTimeFormat('es-CO', { month: 'long' })

// Las fechas llegan como AAAA-MM-DD, se usa el mediodía para que la zona horaria no mueva el día
const atNoon = (iso: string) => new Date(`${iso}T12:00:00`)

export const dayTitle = (iso: string) => {
  const text = dayFmt.format(atNoon(iso))
  return text.charAt(0).toUpperCase() + text.slice(1)
}
export const shortDate = (iso: string) => shortFmt.format(atNoon(iso))
export const monthLabel = (ym: string) => monthFmt.format(atNoon(`${ym}-15`)).replace('.', '')
export const monthName = (ym: string) => monthLongFmt.format(atNoon(`${ym}-15`))

export function today(): string {
  const now = new Date()
  return new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10)
}

export function daysBetween(fromIso: string, toIso: string): number {
  return Math.round((atNoon(toIso).getTime() - atNoon(fromIso).getTime()) / 86400000)
}

export const parseDecimal = (text: string) => Number(text.trim().replace(',', '.'))
