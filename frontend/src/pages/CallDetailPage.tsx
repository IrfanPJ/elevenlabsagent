import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, Phone } from 'lucide-react'
import { useNavigate, useParams } from 'react-router-dom'
import { getCall } from '../api/calls'
import { StatusBadge } from '../components/ui/Badge'
import { CenteredSpinner } from '../components/ui/Spinner'
import { Transcript } from '../components/conversation/Transcript'
import { ToolExecutionList } from '../components/conversation/ToolExecutionList'
import { formatDateTime, formatDuration, formatPhone } from '../lib/format'

export function CallDetailPage() {
  const { callId } = useParams<{ callId: string }>()
  const navigate = useNavigate()

  const callQuery = useQuery({
    queryKey: ['calls', callId],
    queryFn: () => getCall(callId!),
    enabled: Boolean(callId),
  })

  if (callQuery.isLoading) {
    return <CenteredSpinner />
  }

  const call = callQuery.data
  if (!call) {
    return <p className="text-sm text-slate-500 dark:text-slate-400">Call not found.</p>
  }

  return (
    <div className="space-y-4">
      <button
        type="button"
        onClick={() => navigate('/calls')}
        className="inline-flex items-center gap-1 text-sm font-medium text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to calls
      </button>

      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="mb-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600 dark:bg-indigo-500/10 dark:text-indigo-400">
              <Phone className="h-5 w-5" />
            </div>
            <div>
              <p className="text-sm font-semibold text-slate-900 dark:text-slate-50">
                {formatPhone(call.from_number)} → {formatPhone(call.to_number)}
              </p>
              <p className="text-xs capitalize text-slate-500 dark:text-slate-400">{call.direction} call</p>
            </div>
          </div>
          <StatusBadge status={call.status} />
        </div>
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <div>
            <p className="text-xs uppercase text-slate-400 dark:text-slate-500">Started</p>
            <p className="text-sm text-slate-700 dark:text-slate-200">{formatDateTime(call.started_at)}</p>
          </div>
          <div>
            <p className="text-xs uppercase text-slate-400 dark:text-slate-500">Ended</p>
            <p className="text-sm text-slate-700 dark:text-slate-200">{formatDateTime(call.ended_at)}</p>
          </div>
          <div>
            <p className="text-xs uppercase text-slate-400 dark:text-slate-500">Duration</p>
            <p className="text-sm text-slate-700 dark:text-slate-200">{formatDuration(call.duration_seconds)}</p>
          </div>
          <div>
            <p className="text-xs uppercase text-slate-400 dark:text-slate-500">Recording</p>
            {call.recording_url ? (
              <a
                href={call.recording_url}
                target="_blank"
                rel="noreferrer"
                className="text-sm font-medium text-indigo-600 hover:underline dark:text-indigo-400"
              >
                Listen
              </a>
            ) : (
              <p className="text-sm text-slate-700 dark:text-slate-200">—</p>
            )}
          </div>
        </div>
      </div>

      {call.conversation && (
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="mb-3 text-sm font-semibold text-slate-700 dark:text-slate-200">Summary</h2>
          <p className="text-sm text-slate-600 dark:text-slate-300">
            {call.conversation.summary ?? 'No summary generated for this conversation.'}
          </p>
          {call.conversation.sentiment && (
            <p className="mt-2 text-xs uppercase text-slate-400 dark:text-slate-500">
              Sentiment: <span className="font-medium text-slate-600 dark:text-slate-300">{call.conversation.sentiment}</span>
            </p>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-700 dark:border-slate-800 dark:text-slate-200">
            Transcript
          </h2>
          <div className="max-h-[32rem] overflow-y-auto">
            <Transcript messages={call.conversation?.transcript ?? []} />
          </div>
        </div>
        <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-700 dark:border-slate-800 dark:text-slate-200">
            Tool Executions
          </h2>
          <div className="max-h-[32rem] overflow-y-auto">
            <ToolExecutionList executions={call.tool_executions} />
          </div>
        </div>
      </div>
    </div>
  )
}
