import Link from 'next/link'
import type { Item } from '@/lib/types'
import { StatusBadge } from './StatusBadge'
import { formatDistanceToNow } from '@/lib/utils'

export function ItemCard({ item }: { item: Item }) {
  const title = item.extracted_title || 'Untitled Item'
  const age = formatDistanceToNow(item.created_at)

  return (
    <Link
      href={`/items/${item.id}`}
      className="block bg-white rounded-lg border border-gray-200 p-4 hover:border-brand-300 hover:shadow-sm transition-all"
    >
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="text-sm font-medium text-gray-900 truncate">{title}</p>
          {item.extracted_brand && (
            <p className="text-xs text-gray-500 mt-0.5">{item.extracted_brand}</p>
          )}
        </div>
        <StatusBadge status={item.status} />
      </div>

      <div className="mt-3 flex items-center gap-3 text-xs text-gray-400">
        <span>{item.estimated_category || 'Uncategorized'}</span>
        <span>·</span>
        <span>{age}</span>
        {item.ai_confidence !== null && (
          <>
            <span>·</span>
            <span>{Math.round(item.ai_confidence * 100)}% confidence</span>
          </>
        )}
      </div>
    </Link>
  )
}
