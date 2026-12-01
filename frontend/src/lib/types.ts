export type Role = 'user' | 'admin'

export type User = {
  id: number
  name: string
  email: string
  role: Role
  created_at: string
}

export type Category = {
  id: number
  name: string
  description: string
  icon: string
}

export type Factor = {
  id: number
  category_id: number
  category_name: string
  name: string
  unit: string
  kg_co2_per_unit: number
  source: string
  active: boolean
}

export type Activity = {
  id: number
  factor_id: number
  factor_name: string
  category_id: number
  category_name: string
  unit: string
  quantity: number
  co2_kg: number
  date: string
  note: string | null
  created_at: string
}

export type ActivityList = {
  items: Activity[]
  total: number
  page: number
  page_size: number
}

export type ActivityInput = {
  factor_id: number
  quantity: number
  date: string
  note: string | null
}

export type Summary = {
  date_from: string
  date_to: string
  total_co2_kg: number
  activity_count: number
  by_category: { category_id: number; category_name: string; co2_kg: number }[]
  by_month: { month: string; co2_kg: number }[]
  current_month_co2_kg: number
  previous_month_co2_kg: number
  change_percentage: number | null
  top_category: string | null
  recommendations: string[]
}

export type Challenge = {
  id: number
  title: string
  description: string
  category_id: number
  category_name: string
  max_co2_kg: number
  duration_days: number
  active: boolean
}

export type ChallengeState = 'in_progress' | 'completed' | 'failed'

export type Enrollment = {
  id: number
  challenge: Challenge
  start_date: string
  end_date: string
  status: ChallengeState
  emitted_co2_kg: number
  progress_percentage: number
}
