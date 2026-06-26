import { apiClient } from './client'
import type { LeadResponse, LeadStatus, PaginatedResponse } from './types'

export interface ListLeadsParams {
  page?: number
  page_size?: number
  status?: LeadStatus
  search?: string
}

export async function listLeads(params: ListLeadsParams): Promise<PaginatedResponse<LeadResponse>> {
  const { data } = await apiClient.get<PaginatedResponse<LeadResponse>>('/leads', { params })
  return data
}

export async function updateLeadStatus(
  leadId: string,
  payload: { status?: LeadStatus; notes?: string },
): Promise<LeadResponse> {
  const { data } = await apiClient.patch<LeadResponse>(`/leads/${leadId}`, payload)
  return data
}
