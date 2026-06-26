export type LeadStatus = 'new' | 'contacted' | 'qualified' | 'converted' | 'lost'

export type AppointmentStatus = 'scheduled' | 'confirmed' | 'cancelled' | 'completed' | 'no_show'

export type CallStatus = 'in-progress' | 'completed' | 'failed' | 'no-answer' | 'busy'

export type CallDirection = 'inbound' | 'outbound'

export type ConversationStatus = 'active' | 'completed' | 'failed'

export type MessageRole = 'user' | 'agent' | 'tool' | 'system'

export type ToolExecutionStatus = 'success' | 'error'

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface LoginRequest {
  username: string
  password: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  expires_in_minutes: number
}

export interface LeadResponse {
  id: string
  full_name: string
  phone: string
  email: string | null
  source: string
  status: LeadStatus
  notes: string | null
  conversation_id: string | null
  created_at: string
  updated_at: string
}

export interface AppointmentResponse {
  id: string
  customer_name: string
  phone: string
  email: string | null
  service: string
  start_time: string
  end_time: string
  status: AppointmentStatus
  notes: string | null
  conversation_id: string | null
  calendar_event_id: string | null
  created_at: string
  updated_at: string
}

export interface FAQResponse {
  id: string
  question: string
  answer: string
  category: string
  keywords: string[]
}

export interface TranscriptMessageResponse {
  role: MessageRole
  content: string
  timestamp: string
}

export interface ToolExecutionResponse {
  id: string
  conversation_id: string
  tool_name: string
  parameters: Record<string, unknown>
  result: Record<string, unknown>
  status: ToolExecutionStatus
  error_message: string | null
  duration_ms: number
  executed_at: string
}

export interface ConversationResponse {
  id: string
  call_id: string
  elevenlabs_conversation_id: string | null
  status: ConversationStatus
  transcript: TranscriptMessageResponse[]
  summary: string | null
  sentiment: string | null
  customer_name: string | null
  customer_phone: string | null
  lead_id: string | null
  appointment_id: string | null
  started_at: string
  ended_at: string | null
}

export interface ConversationSummary {
  id: string
  call_id: string
  status: ConversationStatus
  summary: string | null
  customer_name: string | null
  customer_phone: string | null
  started_at: string
  ended_at: string | null
  message_count: number
  tool_execution_count: number
}

export interface CallResponse {
  id: string
  twilio_call_sid: string | null
  elevenlabs_conversation_id: string | null
  agent_id: string | null
  from_number: string
  to_number: string
  direction: CallDirection
  status: CallStatus
  started_at: string
  ended_at: string | null
  duration_seconds: number | null
  recording_url: string | null
}

export interface CallDetailResponse extends CallResponse {
  conversation: ConversationResponse | null
  tool_executions: ToolExecutionResponse[]
}

export interface AnalyticsOverview {
  total_calls: number
  completed_calls: number
  failed_calls: number
  average_duration_seconds: number
  total_leads: number
  converted_leads: number
  total_appointments: number
  cancelled_appointments: number
  total_tool_executions: number
  tool_success_rate: number
}

export interface TimeSeriesPoint {
  date: string
  calls: number
  leads: number
  appointments: number
}

export interface AnalyticsTimeSeries {
  points: TimeSeriesPoint[]
}
