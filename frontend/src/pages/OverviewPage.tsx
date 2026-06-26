import { useQuery } from '@tanstack/react-query'
import { CalendarClock, CheckCircle2, Phone, Users } from 'lucide-react'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { getOverview, getTimeSeries } from '../api/analytics'
import { CenteredSpinner } from '../components/ui/Spinner'
import { StatCard } from '../components/ui/StatCard'

export function OverviewPage() {
  const overviewQuery = useQuery({ queryKey: ['analytics', 'overview'], queryFn: getOverview })
  const timeSeriesQuery = useQuery({ queryKey: ['analytics', 'time-series'], queryFn: () => getTimeSeries(14) })

  if (overviewQuery.isLoading || timeSeriesQuery.isLoading) {
    return <CenteredSpinner />
  }

  const overview = overviewQuery.data
  const points = timeSeriesQuery.data?.points ?? []

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Total Calls" value={overview?.total_calls ?? 0} icon={Phone} accent="indigo" />
        <StatCard
          label="Avg. Duration"
          value={`${Math.round(overview?.average_duration_seconds ?? 0)}s`}
          icon={CheckCircle2}
          accent="emerald"
        />
        <StatCard label="Total Leads" value={overview?.total_leads ?? 0} icon={Users} accent="amber" />
        <StatCard label="Appointments" value={overview?.total_appointments ?? 0} icon={CalendarClock} accent="rose" />
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Completed Calls" value={overview?.completed_calls ?? 0} icon={CheckCircle2} accent="emerald" />
        <StatCard label="Failed Calls" value={overview?.failed_calls ?? 0} icon={Phone} accent="rose" />
        <StatCard label="Converted Leads" value={overview?.converted_leads ?? 0} icon={Users} accent="emerald" />
        <StatCard
          label="Tool Success Rate"
          value={`${Math.round(overview?.tool_success_rate ?? 0)}%`}
          icon={CheckCircle2}
          accent="indigo"
        />
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="mb-4 text-sm font-semibold text-slate-700 dark:text-slate-200">Last 14 days</h2>
        <ResponsiveContainer width="100%" height={280}>
          <AreaChart data={points}>
            <defs>
              <linearGradient id="callsGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#6366f1" stopOpacity={0.4} />
                <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="currentColor" className="text-slate-100 dark:text-slate-800" />
            <XAxis dataKey="date" tick={{ fontSize: 12 }} stroke="currentColor" className="text-slate-400" />
            <YAxis tick={{ fontSize: 12 }} stroke="currentColor" className="text-slate-400" allowDecimals={false} />
            <Tooltip
              contentStyle={{ borderRadius: 8, border: '1px solid #e2e8f0', fontSize: 12 }}
              labelStyle={{ fontWeight: 600 }}
            />
            <Area type="monotone" dataKey="calls" name="Calls" stroke="#6366f1" fill="url(#callsGradient)" />
            <Area type="monotone" dataKey="leads" name="Leads" stroke="#f59e0b" fill="transparent" />
            <Area type="monotone" dataKey="appointments" name="Appointments" stroke="#10b981" fill="transparent" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
