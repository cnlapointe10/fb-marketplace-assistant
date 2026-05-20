import clsx from 'clsx'
import type { ItemStatus } from '@/lib/types'

const config: Record<
  ItemStatus,
  { label: string; className: string }
> = {
  pending: { label: 'Pending', className: 'bg-gray-100 text-gray-600' },
  processing: { label: 'Processing', className: 'bg-yellow-100 text-yellow-700' },
  analyzed: { label: 'Analyzed', className: 'bg-blue-100 text-blue-700' },
  listed: { label: 'Listed', className: 'bg-green-100 text-green-700' },
  exported: { label: 'Exported', className: 'bg-purple-100 text-purple-700' },
  archived: { label: 'Archived', className: 'bg-gray-100 text-gray-400' },
}

export function StatusBadge({ status }: { status: ItemStatus }) {
  const { label, className } = config[status] ?? config.pending
  return (
    <span
      className={clsx(
        'inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium',
        className
      )}
    >
      {label}
    </span>
  )
}
