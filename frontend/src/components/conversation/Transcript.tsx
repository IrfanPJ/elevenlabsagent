import { Bot, User, Wrench, Terminal } from 'lucide-react'
import type { TranscriptMessageResponse } from '../../api/types'
import { cn } from '../../lib/cn'
import { formatDateTime } from '../../lib/format'

const ROLE_ICON = {
  user: User,
  agent: Bot,
  tool: Wrench,
  system: Terminal,
}

const ROLE_LABEL: Record<TranscriptMessageResponse['role'], string> = {
  user: 'Customer',
  agent: 'Agent',
  tool: 'Tool',
  system: 'System',
}

export function Transcript({ messages }: { messages: TranscriptMessageResponse[] }) {
  if (messages.length === 0) {
    return <p className="px-4 py-6 text-center text-sm text-slate-400 dark:text-slate-500">No transcript available.</p>
  }

  return (
    <div className="space-y-3 p-4">
      {messages.map((message, index) => {
        const Icon = ROLE_ICON[message.role]
        const isUser = message.role === 'user'
        return (
          <div key={index} className={cn('flex gap-3', isUser ? 'flex-row' : 'flex-row')}>
            <div
              className={cn(
                'flex h-8 w-8 shrink-0 items-center justify-center rounded-full',
                isUser
                  ? 'bg-indigo-50 text-indigo-600 dark:bg-indigo-500/10 dark:text-indigo-400'
                  : 'bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400',
              )}
            >
              <Icon className="h-4 w-4" />
            </div>
            <div className="flex-1 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 dark:border-slate-800 dark:bg-slate-900/60">
              <div className="mb-1 flex items-center justify-between gap-2">
                <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
                  {ROLE_LABEL[message.role]}
                </span>
                <span className="text-xs text-slate-400 dark:text-slate-500">{formatDateTime(message.timestamp)}</span>
              </div>
              <p className="whitespace-pre-wrap text-sm text-slate-700 dark:text-slate-200">{message.content}</p>
            </div>
          </div>
        )
      })}
    </div>
  )
}
