import type { IconName } from '../ui/Icon'

type Look = { color: string; icon: IconName; verb: string }

// Colores tomados del paisaje: lago, flor de guayacán amarillo, guayacán rosado y orquídea
const LOOKS: Record<string, Look> = {
  Transporte: { color: '#2F6690', icon: 'bus', verb: 'Te moviste' },
  Energía: { color: '#D9A21B', icon: 'bolt', verb: 'Consumiste' },
  Alimentación: { color: '#C23E78', icon: 'bowl', verb: 'Comiste' },
  Residuos: { color: '#6A5AA8', icon: 'bin', verb: 'Desechaste' },
}

const FALLBACK: Look = { color: '#4F7A5B', icon: 'leaf', verb: 'Registraste' }

export const lookOf = (categoryName: string): Look => LOOKS[categoryName] ?? FALLBACK

// Referencia de 2 toneladas de CO₂ al año por persona, repartida en 12 meses
export const MONTHLY_REFERENCE_KG = 2000 / 12
