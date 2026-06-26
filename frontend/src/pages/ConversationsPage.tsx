import { useQuery } from '@tanstack/react-query'
import { MessageSquare } from 'lucide-react'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { listConversations } from '../api/conversations'
import type { ConversationStatus } from '../api/types'
import { StatusBadge } from '../components/ui/Badge'
import { EmptyState } from '../components/ui/EmptyState'
import { Pagination } from '../components/ui/Pagination'
import { SearchInput } from '../components/ui/SearchInput'
import { CenteredSpinner } from '../components/ui/Spinner'
import { formatDateTime, formatPhone } from '../lib/format'

const STATUS_OPTIONS: { label: string; value: ConversationStatus | '' }[] = [
  { label: 'All statuses', value: '' },
  { label: 'Active', value: 'active' },
  { label: 'Completed', value: 'completed' },
  { label: 'Failed', value: 'failed' },
]

export function ConversationsPage() {
  const navigate = useNavigate()
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<ConversationStatus | ''>('')

  const conversationsQuery = useQuery({
    queryKey: ['conversations', page, search, status],
    queryFn: () =>
      listConversations({ page, page_size: 20, search: search || undefined, status: status || undefined }),
  })

  const conversations = conversationsQuery.data?.items ?? []

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <div className="w-72">
          <SearchInput value={search} onChange={(value) => { setSearch(value); setPage(1) }} placeholder="Search by name or phone…" />
        </div>
        <select
          value={status}
          onChange={(event) => { setStatus(event.target.value as ConversationStatus | ''); setPage(1) }}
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
        {conversationsQuery.isLoading ? (
          <CenteredSpinner />
        ) : conversations.length === 0 ? (
          <EmptyState icon={MessageSquare} title="No conversations found" description="Conversations will appear here once calls are processed." />
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800 dark:text-slate-400">
              <tr>
                <th className="px-4 py-3 font-medium">Customer</th>
                <th className="px-4 py-3 font-medium">Phone</th>
                <th className="px-4 py-3 font-medium">Status</th>
                <th className="px-4 py-3 font-medium">Messages</th>
                <th className="px-4 py-3 font-medium">Tools</th>
                <th className="px-4 py-3 font-medium">Started</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {conversations.map((conversation) => (
                <tr
                  key={conversation.id}
                  onClick={() => navigate(`/conversations/${conversation.id}`)}
                  className="cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-800/60"
                >
                  <td className="px-4 py-3 text-slate-700 dark:text-slate-200">
                    {conversation.customer_name ?? 'Unknown caller'}
                  </td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">
                    {formatPhone(conversation.customer_phone)}
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={conversation.status} />
                  </td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{conversation.message_count}</td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{conversation.tool_execution_count}</td>
                  <td className="px-4 py-3 text-slate-500 dark:text-slate-400">{formatDateTime(conversation.started_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {conversationsQuery.data && (
          <Pagination page={conversationsQuery.data.page} totalPages={conversationsQuery.data.total_pages} onPageChange={setPage} />
        )}
      </div>
    </div>
  )
}
