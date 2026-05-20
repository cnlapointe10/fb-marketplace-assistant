'use client'

import { useQuery } from '@tanstack/react-query'
import Link from 'next/link'
import { itemsApi } from '@/lib/api'
import { ItemCard } from '@/components/items/ItemCard'
import { Package, CheckCircle, Download, Clock } from 'lucide-react'

export default function DashboardPage() {
  const { data: allItems } = useQuery({
    queryKey: ['items', {}],
    queryFn: () => itemsApi.list({ page_size: 100 }),
  })

  const { data: recentItems } = useQuery({
    queryKey: ['items', { page: 1, page_size: 6 }],
    queryFn: () => itemsApi.list({ page: 1, page_size: 6 }),
  })

  const items = allItems?.items ?? []
  const stats = {
    total: allItems?.total ?? 0,
    pending: items.filter((i) => i.status === 'pending' || i.status === 'processing').length,
    ready: items.filter((i) => i.status === 'listed').length,
    exported: items.filter((i) => i.status === 'exported').length,
  }

  return (
    <div className="max-w-5xl mx-auto">
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-gray-900">Dashboard</h2>
        <p className="text-sm text-gray-500 mt-1">Overview of your marketplace listings</p>
      </div>

      <div className="grid grid-cols-4 gap-4 mb-8">
        <StatCard label="Total Items" value={stats.total} icon={Package} color="blue" />
        <StatCard label="Processing" value={stats.pending} icon={Clock} color="yellow" />
        <StatCard label="Ready to Export" value={stats.ready} icon={CheckCircle} color="green" />
        <StatCard label="Exported" value={stats.exported} icon={Download} color="purple" />
      </div>

      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">
          Recent Items
        </h3>
        <Link href="/items" className="text-sm text-brand-600 hover:text-brand-700">
          View all →
        </Link>
      </div>

      {recentItems?.items.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-lg border border-dashed border-gray-200">
          <Package size={32} className="mx-auto text-gray-300 mb-3" />
          <p className="text-sm text-gray-500">No items yet.</p>
          <Link
            href="/items/new"
            className="mt-3 inline-flex items-center text-sm text-brand-600 hover:text-brand-700"
          >
            Add your first item →
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {recentItems?.items.map((item) => (
            <ItemCard key={item.id} item={item} />
          ))}
        </div>
      )}
    </div>
  )
}

function StatCard({
  label,
  value,
  icon: Icon,
  color,
}: {
  label: string
  value: number
  icon: React.ComponentType<{ size: number; className: string }>
  color: 'blue' | 'yellow' | 'green' | 'purple'
}) {
  const colors = {
    blue: 'bg-blue-50 text-blue-600',
    yellow: 'bg-yellow-50 text-yellow-600',
    green: 'bg-green-50 text-green-600',
    purple: 'bg-purple-50 text-purple-600',
  }
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <div className="flex items-center gap-3">
        <div className={`p-2 rounded-lg ${colors[color]}`}>
          <Icon size={16} className="text-current" />
        </div>
        <div>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
          <p className="text-xs text-gray-500">{label}</p>
        </div>
      </div>
    </div>
  )
}
