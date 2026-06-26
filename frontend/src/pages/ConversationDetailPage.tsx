import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, MessageSquare } from 'lucide-react'
import { useNavigate, useParams } from 'react-router-dom'
import { getConversation, getConversationToolExecutions } from '../api/conversations'
import { StatusBadge } from '../components/ui/Badge'
import { CenteredSpinner } from '../components/ui/Spinner'
import { Transcript } from '../components/conversation/Transcript'
import { ToolExecutionList } from '../components/conversation/ToolExecutionList'
import { formatDateTime, formatPhone } from '../lib/format'

export function ConversationDetailPage() {
  const { conversationId } = useParams<{ conversationId: string }>()
  const navigate = useNavigate()

  const conversationQuery = useQuery({
    queryKey: ['conversations', conversationId],
    queryFn: () => getConversation(conversationId!),
    enabled: Boolean(conversationId),
  })

  const toolExecutionsQuery = useQuery({
    queryKey: ['conversations', conversationId, 'tool-executions'],
    queryFn: () => getConversationToolExecutions(conversationId!),
    enabled: Boolean(conversationId),
  })

  if (conversationQuery.isLoading) {
    return <CenteredSpinner />
  }

  const conversation = conversationQuery.data
  if (!conversation) {
    return <p className="text-sm text-slate-500 dark:text-slate-400">Conversation not found.</p>
  }

  return (
    <div className="space-y-4">
      <button
        type="button"
        onClick={() => navigate('/conversations')}
        className="inline-flex items-center gap-1 text-sm font-medium text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to conversations
      </button>

      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="mb-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600 dark:bg-indigo-500/10 dark:text-indigo-400">
              <MessageSquare className="h-5 w-5" />
            </div>
            <div>
              <p className="text-sm font-semibold text-slate-900 dark:text-slate-50">
                {conversation.customer_name ?? 'Unknown caller'}
              </p>
              <p className="text-xs text-slate-500 dark:text-slate-400">{formatPhone(conversation.customer_phone)}</p>
            </div>
          </div>
          <StatusBadge status={conversation.status} />
        </div>
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <div>
            <p className="text-xs uppercase text-slate-400 dark:text-slate-500">Started</p>
            <p className="text-sm text-slate-700 dark:text-slate-200">{formatDateTime(conversation.started_at)}</p>
          </div>
          <div>
            <p className="text-xs uppercase text-slate-400 dark:text-slate-500">Ended</p>
            <p className="text-sm text-slate-700 dark:text-slate-200">{formatDateTime(conversation.ended_at)}</p>
          </div>
          <div>
            <p className="text-xs uppercase text-slate-400 dark:text-slate-500">Lead</p>
            <p className="text-sm text-slate-700 dark:text-slate-200">{conversation.lead_id ?? '—'}</p>
          </div>
          <div>
            <p className="text-xs uppercase text-slate-400 dark:text-slate-500">Appointment</p>
            <p className="text-sm text-slate-700 dark:text-slate-200">{conversation.appointment_id ?? '—'}</p>
          </div>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="mb-3 text-sm font-semibold text-slate-700 dark:text-slate-200">Summary</h2>
        <p className="text-sm text-slate-600 dark:text-slate-300">
          {conversation.summary ?? 'No summary generated for this conversation.'}
        </p>
        {conversation.sentiment && (
          <p className="mt-2 text-xs uppercase text-slate-400 dark:text-slate-500">
            Sentiment: <span className="font-medium text-slate-600 dark:text-slate-300">{conversation.sentiment}</span>
          </p>
        )}
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-700 dark:border-slate-800 dark:text-slate-200">
            Transcript
          </h2>
          <div className="max-h-[32rem] overflow-y-auto">
            <Transcript messages={conversation.transcript} />
          </div>
        </div>
        <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-700 dark:border-slate-800 dark:text-slate-200">
            Tool Executions
          </h2>
          <div className="max-h-[32rem] overflow-y-auto">
            {toolExecutionsQuery.isLoading ? (
              <CenteredSpinner />
            ) : (
              <ToolExecutionList executions={toolExecutionsQuery.data ?? []} />
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
