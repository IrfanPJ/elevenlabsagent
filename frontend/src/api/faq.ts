import { apiClient } from './client'
import type { FAQResponse, PaginatedResponse } from './types'

export async function listFaqs(params: { page?: number; page_size?: number }): Promise<PaginatedResponse<FAQResponse>> {
  const { data } = await apiClient.get<PaginatedResponse<FAQResponse>>('/faq', { params })
  return data
}

export async function createFaq(payload: {
  question: string
  answer: string
  category?: string
  keywords?: string[]
}): Promise<FAQResponse> {
  const { data } = await apiClient.post<FAQResponse>('/faq', payload)
  return data
}
