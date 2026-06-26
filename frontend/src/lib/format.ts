import { format, formatDistanceToNow } from 'date-fns'

export function formatDateTime(value: string | null | undefined): string {
  if (!value) return '—'
  return format(new Date(value), 'MMM d, yyyy h:mm a')
}

export function formatRelative(value: string | null | undefined): string {
  if (!value) return '—'
  return formatDistanceToNow(new Date(value), { addSuffix: true })
}

export function formatDuration(seconds: number | null | undefined): string {
  if (seconds == null) return '—'
  const minutes = Math.floor(seconds / 60)
  const remainder = Math.round(seconds % 60)
  if (minutes === 0) return `${remainder}s`
  return `${minutes}m ${remainder}s`
}

export function formatPhone(value: string | null | undefined): string {
  return value && value !== 'unknown' ? value : '—'
}
