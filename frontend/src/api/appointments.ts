import { apiClient } from './client'
import type { AppointmentResponse, AppointmentStatus, PaginatedResponse } from './types'

export interface ListAppointmentsParams {
  page?: number
  page_size?: number
  status?: AppointmentStatus
  search?: string
}

export async function listAppointments(
  params: ListAppointmentsParams,
): Promise<PaginatedResponse<AppointmentResponse>> {
  const { data } = await apiClient.get<PaginatedResponse<AppointmentResponse>>('/appointments', { params })
  return data
}

export async function cancelAppointment(appointmentId: string, reason?: string): Promise<AppointmentResponse> {
  const { data } = await apiClient.post<AppointmentResponse>(`/appointments/${appointmentId}/cancel`, { reason })
  return data
}
