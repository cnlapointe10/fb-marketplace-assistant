'use client'

import { useQuery } from '@tanstack/react-query'
import { queueApi } from '@/lib/api'
import { Activity, Server, Loader2 } from 'lucide-react'

export default function QueuePage() {
  const { data, isLoading, dataUpdatedAt } = useQuery({
    queryKey: ['queue'],
    queryFn: queueApi.status,
    refetchInterval: 5000,
  })

  const lastUpdated = dataUpdatedAt
    ? new Date(dataUpdatedAt).toLocaleTimeString()
    : null

  return (
    <div className="max-w-2xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-gray-900">Task Queue</h2>
        {isLoading && <Loader2 size={16} className="animate-spin text-gray-400" />}
        {lastUpdated && !isLoading && (
          <p className="text-xs text-gray-400">Updated {lastUpdated}</p>
        )}
      </div>

      <div className="grid grid-cols-2 gap-4 mb-6">
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-green-50 rounded-lg">
              <Activity size={16} className="text-green-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">{data?.active_tasks ?? 0}</p>
              <p className="text-xs text-gray-500">Active Tasks</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-yellow-50 rounded-lg">
              <Activity size={16} className="text-yellow-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">{data?.queued_tasks ?? 0}</p>
              <p className="text-xs text-gray-500">Queued Tasks</p>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg border border-gray-200 p-4">
        <div className="flex items-center gap-2 mb-3">
          <Server size={14} className="text-gray-400" />
          <h3 className="text-sm font-medium text-gray-700">Workers</h3>
        </div>
        {!data || data.workers.length === 0 ? (
          <p className="text-sm text-gray-400">No workers connected.</p>
        ) : (
          <div className="space-y-2">
            {data.workers.map((w) => (
              <div key={w} className="flex items-center gap-2">
                <span className="w-2 h-2 bg-green-500 rounded-full" />
                <span className="text-sm text-gray-700 font-mono">{w}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
