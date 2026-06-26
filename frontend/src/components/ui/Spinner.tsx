import { Loader2 } from 'lucide-react'
import { cn } from '../../lib/cn'

export function Spinner({ className }: { className?: string }) {
  return <Loader2 className={cn('h-5 w-5 animate-spin text-indigo-500', className)} />
}

export function CenteredSpinner() {
  return (
    <div className="flex h-48 items-center justify-center">
      <Spinner />
    </div>
  )
}
