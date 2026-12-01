import { http } from '../http'
import type { Activity, ActivityInput, ActivityList } from '../types'

export const PAGE_SIZE = 15

export const fetchActivities = (page: number, categoryId: number | null) =>
  http
    .get<ActivityList>('/activities', {
      params: { page, page_size: PAGE_SIZE, ...(categoryId ? { category_id: categoryId } : {}) },
    })
    .then((r) => r.data)

export const createActivity = (input: ActivityInput) => http.post<Activity>('/activities', input).then((r) => r.data)

export const updateActivity = (id: number, input: ActivityInput) =>
  http.put<Activity>(`/activities/${id}`, input).then((r) => r.data)

export const deleteActivity = (id: number) => http.delete(`/activities/${id}`)
