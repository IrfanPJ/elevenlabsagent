import type { ToolExecutionResponse } from '../../api/types'
import { StatusBadge } from '../ui/Badge'
import { EmptyState } from '../ui/EmptyState'
import { Wrench } from 'lucide-react'
import { formatDateTime } from '../../lib/format'

export function ToolExecutionList({ executions }: { executions: ToolExecutionResponse[] }) {
  if (executions.length === 0) {
    return <EmptyState icon={Wrench} title="No tool executions" description="No tools were invoked during this conversation." />
  }

  return (
    <div className="divide-y divide-slate-100 dark:divide-slate-800">
      {executions.map((execution) => (
        <div key={execution.id} className="space-y-2 p-4">
          <div className="flex items-center justify-between gap-3">
            <span className="font-mono text-sm font-semibold text-slate-800 dark:text-slate-100">
              {execution.tool_name}
            </span>
            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-400 dark:text-slate-500">{execution.duration_ms}ms</span>
              <StatusBadge status={execution.status} />
            </div>
          </div>
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            <div>
              <p className="mb-1 text-xs font-medium uppercase text-slate-400 dark:text-slate-500">Parameters</p>
              <pre className="overflow-x-auto rounded-md bg-slate-50 p-2 text-xs text-slate-600 dark:bg-slate-900/60 dark:text-slate-300">
                {JSON.stringify(execution.parameters, null, 2)}
              </pre>
            </div>
            <div>
              <p className="mb-1 text-xs font-medium uppercase text-slate-400 dark:text-slate-500">Result</p>
              <pre className="overflow-x-auto rounded-md bg-slate-50 p-2 text-xs text-slate-600 dark:bg-slate-900/60 dark:text-slate-300">
                {JSON.stringify(execution.result, null, 2)}
              </pre>
            </div>
          </div>
          {execution.error_message && (
            <p className="text-xs text-rose-600 dark:text-rose-400">{execution.error_message}</p>
          )}
          <p className="text-xs text-slate-400 dark:text-slate-500">{formatDateTime(execution.executed_at)}</p>
        </div>
      ))}
    </div>
  )
}
