import clsx from 'clsx'

type Variant = 'green' | 'red' | 'yellow' | 'blue' | 'gray' | 'orange'

const VARIANTS: Record<Variant, string> = {
  green: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  red: 'bg-red-50 text-red-700 ring-red-200',
  yellow: 'bg-amber-50 text-amber-700 ring-amber-200',
  blue: 'bg-blue-50 text-blue-700 ring-blue-200',
  gray: 'bg-slate-100 text-slate-600 ring-slate-200',
  orange: 'bg-orange-50 text-orange-700 ring-orange-200',
}

interface BadgeProps {
  children: React.ReactNode
  variant?: Variant
  className?: string
}

export function Badge({ children, variant = 'gray', className }: BadgeProps) {
  return (
    <span
      className={clsx(
        'inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset font-mono',
        VARIANTS[variant],
        className
      )}
    >
      {children}
    </span>
  )
}

export function statusVariant(status: string): Variant {
  const map: Record<string, Variant> = {
    active: 'green',
    inactive: 'gray',
    churned: 'red',
    prospect: 'blue',
    open: 'blue',
    in_progress: 'yellow',
    done: 'green',
    cancelled: 'gray',
    completed: 'green',
    failed: 'red',
    pending: 'yellow',
    error: 'red',
  }
  return map[status] ?? 'gray'
}
