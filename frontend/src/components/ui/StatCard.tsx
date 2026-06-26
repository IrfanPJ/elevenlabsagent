import type { LucideIcon } from 'lucide-react'
import { cn } from '../../lib/cn'

interface StatCardProps {
  label: string
  value: string | number
  icon: LucideIcon
  accent?: 'indigo' | 'emerald' | 'amber' | 'rose'
}

const ACCENT_CLASSES: Record<NonNullable<StatCardProps['accent']>, string> = {
  indigo: 'bg-indigo-50 text-indigo-600 dark:bg-indigo-500/10 dark:text-indigo-400',
  emerald: 'bg-emerald-50 text-emerald-600 dark:bg-emerald-500/10 dark:text-emerald-400',
  amber: 'bg-amber-50 text-amber-600 dark:bg-amber-500/10 dark:text-amber-400',
  rose: 'bg-rose-50 text-rose-600 dark:bg-rose-500/10 dark:text-rose-400',
}

export function StatCard({ label, value, icon: Icon, accent = 'indigo' }: StatCardProps) {
  return (
    <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <div className={cn('flex h-11 w-11 shrink-0 items-center justify-center rounded-lg', ACCENT_CLASSES[accent])}>
        <Icon className="h-5 w-5" />
      </div>
      <div>
        <p className="text-sm text-slate-500 dark:text-slate-400">{label}</p>
        <p className="text-2xl font-semibold text-slate-900 dark:text-slate-50">{value}</p>
      </div>
    </div>
  )
}
