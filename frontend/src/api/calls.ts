import { apiClient } from './client'
import type { CallDetailResponse, CallResponse, CallStatus, PaginatedResponse } from './types'

export interface ListCallsParams {
  page?: number
  page_size?: number
  status?: CallStatus
  search?: string
}

export async function listCalls(params: ListCallsParams): Promise<PaginatedResponse<CallResponse>> {
  const { data } = await apiClient.get<PaginatedResponse<CallResponse>>('/calls', { params })
  return data
}

export async function getCall(callId: string): Promise<CallDetailResponse> {
  const { data } = await apiClient.get<CallDetailResponse>(`/calls/${callId}`)
  return data
}
