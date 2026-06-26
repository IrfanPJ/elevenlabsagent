import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { CalendarClock } from 'lucide-react'
import { useState } from 'react'
import { cancelAppointment, listAppointments } from '../api/appointments'
import type { AppointmentStatus } from '../api/types'
import { StatusBadge } from '../components/ui/Badge'
import { EmptyState } from '../components/ui/EmptyState'
import { Pagination } from '../components/ui/Pagination'
import { SearchInput } from '../components/ui/SearchInput'
import { CenteredSpinner } from '../components/ui/Spinner'
import { formatDateTime, formatPhone } from '../lib/format'

const STATUS_OPTIONS: { label: string; value: AppointmentStatus | '' }[] = [
  { label: 'All statuses', value: '' },
  { label: 'Scheduled', value: 'scheduled' },
  { label: 'Confirmed', value: 'confirmed' },
  { label: 'Cancelled', value: 'cancelled' },
  { label: 'Completed', value: 'completed' },
  { label: 'No show', value: 'no_show' },
]

export function AppointmentsPage() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<AppointmentStatus | ''>('')
  const queryClient = useQueryClient()

  const appointmentsQuery = useQuery({
    queryKey: ['appointments', page, search, status],
    queryFn: () =>
      listAppointments({ page, page_size: 20, search: search || undefined, status: status || undefined }),
  })

  const cancelMutation = useMutation({
    mutationFn: (appointmentId: string) => cancelAppointment(appointmentId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['appointments'] })
    },
  })

  const appointments = appointmentsQuery.data?.items ?? []

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <div className="w-72">
          <SearchInput value={search} onChange={(value) => { setSearch(value); setPage(1) }} placeholder="Search by name or phone…" />
        </div>
        <select
          value={status}
          onChange={(event) => { setStatus(event.target.value as AppointmentStatus | ''); setPage(1) }}
          className="rounded-md border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 focus:border-indigo-400 focus:outline-none focus:ring-1 focus:ring-indigo-400 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
        >
          {STATUS_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
        {appointmentsQuery.isLoading ? (
          <CenteredSpinner />
        ) : appointments.length === 0 ? (
          <EmptyState icon={CalendarClock} title="No appointments found" description="Booked appointments will appear here." />
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3 font-medium">Customer</th>
                <th className="px-4 py-3 font-medium">Service</th>
                <th className="px-4 py-3 font-medium">Start</th>
                <th className="px-4 py-3 font-medium">Status</th>
                <th className="px-4 py-3 font-medium"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {appointments.map((appointment) => (
                <tr key={appointment.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/60">
                  <td className="px-4 py-3 text-slate-700 dark:text-slate-200">
                    <div>{appointment.customer_name}</div>
                    <div className="text-xs text-slate-400 dark:text-slate-500">{formatPhone(appointment.phone)}</div>
                  </td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{appointment.service}</td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{formatDateTime(appointment.start_time)}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={appointment.status} />
                  </td>
                  <td className="px-4 py-3 text-right">
                    {appointment.status !== 'cancelled' && appointment.status !== 'completed' && (
                      <button
                        type="button"
                        onClick={() => cancelMutation.mutate(appointment.id)}
                        disabled={cancelMutation.isPending}
                        className="text-sm font-medium text-rose-600 hover:underline disabled:opacity-50 dark:text-rose-400"
                      >
                        Cancel
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {appointmentsQuery.data && (
          <Pagination page={appointmentsQuery.data.page} totalPages={appointmentsQuery.data.total_pages} onPageChange={setPage} />
        )}
      </div>
    </div>
  )
}
