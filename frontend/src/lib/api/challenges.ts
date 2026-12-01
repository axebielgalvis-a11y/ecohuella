import { http } from '../http'
import type { Challenge, Enrollment } from '../types'

export const fetchChallenges = () => http.get<Challenge[]>('/challenges').then((r) => r.data)

export const fetchEnrollments = () => http.get<Enrollment[]>('/challenges/mine').then((r) => r.data)

export const joinChallenge = (id: number) => http.post<Enrollment>(`/challenges/${id}/join`).then((r) => r.data)
