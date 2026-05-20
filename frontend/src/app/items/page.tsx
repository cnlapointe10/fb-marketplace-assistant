'use client'

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import Link from 'next/link'
import { itemsApi } from '@/lib/api'
import { ItemCard } from '@/components/items/ItemCard'
import type { ItemStatus } from '@/lib/types'
import { Plus } from 'lucide-react'
import clsx from 'clsx'

const STATUS_TABS: { value: ItemStatus | undefined; label: string }[] = [
  { value: undefined, label: 'All' },
  { value: 'pending', label: 'Pending' },
  { value: 'processing', label: 'Processing' },
  { value: 'analyzed', label: 'Analyzed' },
  { value: 'listed', label: 'Listed' },
  { value: 'exported', label: 'Exported' },
  { value: 'archived', label: 'Archived' },
]

export default function ItemsPage() {
  const [status, setStatus] = useState<ItemStatus | undefined>(undefined)
  const [page, setPage] = useState(1)

  const { data, isLoading } = useQuery({
    queryKey: ['items', { status, page }],
    queryFn: () => itemsApi.list({ status, page, page_size: 12 }),
  })

  return (
    <div className="max-w-5xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-gray-900">Items</h2>
        <Link
          href="/items/new"
          className="inline-flex items-center gap-2 px-4 py-2 bg-brand-600 text-white text-sm font-medium rounded-lg hover:bg-brand-700 transition-colors"
        >
          <Plus size={16} />
          Add Item
        </Link>
      </div>

      <div className="flex gap-1 mb-6 bg-gray-100 p-1 rounded-lg w-fit">
        {STATUS_TABS.map((tab) => (
          <button
            key={String(tab.value)}
            onClick={() => { setStatus(tab.value); setPage(1) }}
            className={clsx(
              'px-3 py-1.5 text-sm font-medium rounded-md transition-colors',
              status === tab.value
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            )}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {isLoading ? (
        <div className="text-center py-12 text-sm text-gray-500">Loading…</div>
      ) : data?.items.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-lg border border-dashed border-gray-200">
          <p className="text-sm text-gray-500">No items found.</p>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
            {data?.items.map((item) => (
              <ItemCard key={item.id} item={item} />
            ))}
          </div>

          {(data?.total_pages ?? 1) > 1 && (
            <div className="flex justify-center gap-2">
              <button
                disabled={page === 1}
                onClick={() => setPage((p) => p - 1)}
                className="px-3 py-1 text-sm border rounded disabled:opacity-40"
              >
                Previous
              </button>
              <span className="px-3 py-1 text-sm text-gray-600">
                {page} / {data?.total_pages}
              </span>
              <button
                disabled={page === data?.total_pages}
                onClick={() => setPage((p) => p + 1)}
                className="px-3 py-1 text-sm border rounded disabled:opacity-40"
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
