import { http } from '../http'
import type { Challenge, Factor } from '../types'

export type FactorInput = Omit<Factor, 'id' | 'category_name'>
export type ChallengeInput = Omit<Challenge, 'id' | 'category_name'>

export const fetchAllFactors = () => http.get<Factor[]>('/admin/factors').then((r) => r.data)

export const fetchAllChallenges = () => http.get<Challenge[]>('/admin/challenges').then((r) => r.data)

export const saveFactor = (input: FactorInput, id?: number) =>
  (id ? http.put<Factor>(`/admin/factors/${id}`, input) : http.post<Factor>('/admin/factors', input)).then((r) => r.data)

export const saveChallenge = (input: ChallengeInput, id?: number) =>
  (id ? http.put<Challenge>(`/admin/challenges/${id}`, input) : http.post<Challenge>('/admin/challenges', input)).then(
    (r) => r.data,
  )
