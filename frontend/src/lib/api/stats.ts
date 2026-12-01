import { http } from '../http'
import type { Summary } from '../types'

export const fetchSummary = () => http.get<Summary>('/stats/summary').then((r) => r.data)
