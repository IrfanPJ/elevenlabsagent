import { useQuery } from '@tanstack/react-query'
import { Phone } from 'lucide-react'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { listCalls } from '../api/calls'
import type { CallStatus } from '../api/types'
import { StatusBadge } from '../components/ui/Badge'
import { EmptyState } from '../components/ui/EmptyState'
import { Pagination } from '../components/ui/Pagination'
import { SearchInput } from '../components/ui/SearchInput'
import { CenteredSpinner } from '../components/ui/Spinner'
import { formatDateTime, formatDuration, formatPhone } from '../lib/format'

const STATUS_OPTIONS: { label: string; value: CallStatus | '' }[] = [
  { label: 'All statuses', value: '' },
  { label: 'In progress', value: 'in-progress' },
  { label: 'Completed', value: 'completed' },
  { label: 'Failed', value: 'failed' },
  { label: 'No answer', value: 'no-answer' },
  { label: 'Busy', value: 'busy' },
]

export function CallsPage() {
  const navigate = useNavigate()
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<CallStatus | ''>('')

  const callsQuery = useQuery({
    queryKey: ['calls', page, search, status],
    queryFn: () => listCalls({ page, page_size: 20, search: search || undefined, status: status || undefined }),
  })

  const calls = callsQuery.data?.items ?? []

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <div className="w-72">
          <SearchInput value={search} onChange={(value) => { setSearch(value); setPage(1) }} placeholder="Search by phone…" />
        </div>
        <select
          value={status}
          onChange={(event) => { setStatus(event.target.value as CallStatus | ''); setPage(1) }}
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
        {callsQuery.isLoading ? (
          <CenteredSpinner />
        ) : calls.length === 0 ? (
          <EmptyState icon={Phone} title="No calls found" description="Calls will appear here once received." />
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3 font-medium">From</th>
                <th className="px-4 py-3 font-medium">To</th>
                <th className="px-4 py-3 font-medium">Direction</th>
                <th className="px-4 py-3 font-medium">Status</th>
                <th className="px-4 py-3 font-medium">Duration</th>
                <th className="px-4 py-3 font-medium">Started</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {calls.map((call) => (
                <tr
                  key={call.id}
                  onClick={() => navigate(`/calls/${call.id}`)}
                  className="cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-800/60"
                >
                  <td className="px-4 py-3 text-slate-700 dark:text-slate-200">{formatPhone(call.from_number)}</td>
                  <td className="px-4 py-3 text-slate-700 dark:text-slate-200">{formatPhone(call.to_number)}</td>
                  <td className="px-4 py-3 capitalize text-slate-500 dark:text-slate-400">{call.direction}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={call.status} />
                  </td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{formatDuration(call.duration_seconds)}</td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{formatDateTime(call.started_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {callsQuery.data && (
          <Pagination page={callsQuery.data.page} totalPages={callsQuery.data.total_pages} onPageChange={setPage} />
        )}
      </div>
    </div>
  )
}
