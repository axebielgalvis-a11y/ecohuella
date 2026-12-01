import { http } from '../http'
import type { Category, Factor } from '../types'

export const fetchCategories = () => http.get<Category[]>('/categories').then((r) => r.data)

export const fetchFactors = () => http.get<Factor[]>('/factors').then((r) => r.data)
