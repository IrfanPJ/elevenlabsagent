import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Users } from 'lucide-react'
import { useState } from 'react'
import { listLeads, updateLeadStatus } from '../api/leads'
import type { LeadStatus } from '../api/types'
import { EmptyState } from '../components/ui/EmptyState'
import { Pagination } from '../components/ui/Pagination'
import { SearchInput } from '../components/ui/SearchInput'
import { CenteredSpinner } from '../components/ui/Spinner'
import { formatDateTime, formatPhone } from '../lib/format'

const STATUS_OPTIONS: { label: string; value: LeadStatus | '' }[] = [
  { label: 'All statuses', value: '' },
  { label: 'New', value: 'new' },
  { label: 'Contacted', value: 'contacted' },
  { label: 'Qualified', value: 'qualified' },
  { label: 'Converted', value: 'converted' },
  { label: 'Lost', value: 'lost' },
]

const LEAD_STATUS_VALUES: LeadStatus[] = ['new', 'contacted', 'qualified', 'converted', 'lost']

export function LeadsPage() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<LeadStatus | ''>('')
  const queryClient = useQueryClient()

  const leadsQuery = useQuery({
    queryKey: ['leads', page, search, status],
    queryFn: () => listLeads({ page, page_size: 20, search: search || undefined, status: status || undefined }),
  })

  const updateStatusMutation = useMutation({
    mutationFn: ({ leadId, status: newStatus }: { leadId: string; status: LeadStatus }) =>
      updateLeadStatus(leadId, { status: newStatus }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['leads'] })
    },
  })

  const leads = leadsQuery.data?.items ?? []

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <div className="w-72">
          <SearchInput value={search} onChange={(value) => { setSearch(value); setPage(1) }} placeholder="Search by name or phone…" />
        </div>
        <select
          value={status}
          onChange={(event) => { setStatus(event.target.value as LeadStatus | ''); setPage(1) }}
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
        {leadsQuery.isLoading ? (
          <CenteredSpinner />
        ) : leads.length === 0 ? (
          <EmptyState icon={Users} title="No leads found" description="Leads will appear here once captured from calls." />
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3 font-medium">Name</th>
                <th className="px-4 py-3 font-medium">Phone</th>
                <th className="px-4 py-3 font-medium">Source</th>
                <th className="px-4 py-3 font-medium">Status</th>
                <th className="px-4 py-3 font-medium">Created</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {leads.map((lead) => (
                <tr key={lead.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/60">
                  <td className="px-4 py-3 text-slate-700 dark:text-slate-200">{lead.full_name}</td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{formatPhone(lead.phone)}</td>
                  <td className="px-4 py-3 capitalize text-slate-500 dark:text-slate-400">{lead.source.replace(/_/g, ' ')}</td>
                  <td className="px-4 py-3">
                    <select
                      value={lead.status}
                      onClick={(event) => event.stopPropagation()}
                      onChange={(event) =>
                        updateStatusMutation.mutate({ leadId: lead.id, status: event.target.value as LeadStatus })
                      }
                      className="rounded-md border border-slate-200 bg-white px-2 py-1 text-xs capitalize text-slate-700 focus:border-indigo-400 focus:outline-none focus:ring-1 focus:ring-indigo-400 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
                    >
                      {LEAD_STATUS_VALUES.map((value) => (
                        <option key={value} value={value}>
                          {value}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{formatDateTime(lead.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {leadsQuery.data && (
          <Pagination page={leadsQuery.data.page} totalPages={leadsQuery.data.total_pages} onPageChange={setPage} />
        )}
      </div>
    </div>
  )
}
