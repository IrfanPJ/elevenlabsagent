import { apiClient } from './client'
import type {
  ConversationResponse,
  ConversationStatus,
  ConversationSummary,
  PaginatedResponse,
  ToolExecutionResponse,
} from './types'

export interface ListConversationsParams {
  page?: number
  page_size?: number
  status?: ConversationStatus
  search?: string
}

export async function listConversations(
  params: ListConversationsParams,
): Promise<PaginatedResponse<ConversationSummary>> {
  const { data } = await apiClient.get<PaginatedResponse<ConversationSummary>>('/conversations', { params })
  return data
}

export async function getConversation(conversationId: string): Promise<ConversationResponse> {
  const { data } = await apiClient.get<ConversationResponse>(`/conversations/${conversationId}`)
  return data
}

export async function getConversationToolExecutions(conversationId: string): Promise<ToolExecutionResponse[]> {
  const { data } = await apiClient.get<ToolExecutionResponse[]>(
    `/conversations/${conversationId}/tool-executions`,
  )
  return data
}
