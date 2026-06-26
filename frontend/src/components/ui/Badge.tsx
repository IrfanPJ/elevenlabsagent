import { cn } from '../../lib/cn'

type BadgeTone = 'neutral' | 'success' | 'warning' | 'danger' | 'info'

const TONE_CLASSES: Record<BadgeTone, string> = {
  neutral: 'bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300',
  success: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300',
  warning: 'bg-amber-100 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300',
  danger: 'bg-rose-100 text-rose-700 dark:bg-rose-900/40 dark:text-rose-300',
  info: 'bg-sky-100 text-sky-700 dark:bg-sky-900/40 dark:text-sky-300',
}

const STATUS_TONE: Record<string, BadgeTone> = {
  new: 'info',
  contacted: 'warning',
  qualified: 'warning',
  converted: 'success',
  lost: 'danger',
  scheduled: 'info',
  confirmed: 'success',
  cancelled: 'danger',
  completed: 'success',
  no_show: 'danger',
  'in-progress': 'info',
  failed: 'danger',
  'no-answer': 'neutral',
  busy: 'warning',
  active: 'info',
  success: 'success',
  error: 'danger',
}

export function Badge({ tone = 'neutral', children }: { tone?: BadgeTone; children: React.ReactNode }) {
  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium capitalize',
        TONE_CLASSES[tone],
      )}
    >
      {children}
    </span>
  )
}

export function StatusBadge({ status }: { status: string }) {
  const tone = STATUS_TONE[status] ?? 'neutral'
  return <Badge tone={tone}>{status.replace(/[-_]/g, ' ')}</Badge>
}
