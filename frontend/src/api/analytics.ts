import { apiClient } from './client'
import type { AnalyticsOverview, AnalyticsTimeSeries } from './types'

export async function getOverview(): Promise<AnalyticsOverview> {
  const { data } = await apiClient.get<AnalyticsOverview>('/analytics/overview')
  return data
}

export async function getTimeSeries(days = 14): Promise<AnalyticsTimeSeries> {
  const { data } = await apiClient.get<AnalyticsTimeSeries>('/analytics/time-series', { params: { days } })
  return data
}
