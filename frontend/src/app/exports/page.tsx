'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { itemsApi, exportsApi } from '@/lib/api'
import { formatDistanceToNow, formatCurrency } from '@/lib/utils'
import { Download, Loader2, CheckCircle2, XCircle } from 'lucide-react'
import type { ExportBatch } from '@/lib/types'

export default function ExportsPage() {
  const qc = useQueryClient()
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set())
  const [latestBatchId, setLatestBatchId] = useState<string | null>(null)

  // Items ready to export (status = listed)
  const { data: readyItems } = useQuery({
    queryKey: ['items', { status: 'listed' }],
    queryFn: () => itemsApi.list({ status: 'listed', page_size: 100 }),
  })

  // Latest batch status polling
  const { data: latestBatch } = useQuery({
    queryKey: ['export-batch', latestBatchId],
    queryFn: () => exportsApi.get(latestBatchId!),
    enabled: !!latestBatchId,
    refetchInterval: (query) => {
      const status = query.state.data?.status
      if (status === 'completed' || status === 'failed') return false
      return 2000
    },
  })

  // Past batches
  const { data: batchHistory } = useQuery({
    queryKey: ['exports'],
    queryFn: () => exportsApi.list({ page_size: 20 }),
  })

  const exportMutation = useMutation({
    mutationFn: () =>
      exportsApi.create({ listing_ids: Array.from(selectedIds) }),
    onSuccess: (data) => {
      setLatestBatchId(data.batch_id)
      setSelectedIds(new Set())
      qc.invalidateQueries({ queryKey: ['exports'] })
      qc.invalidateQueries({ queryKey: ['items'] })
    },
  })

  const listings = readyItems?.items.filter((i) => i.listing) ?? []

  const toggleAll = () => {
    if (selectedIds.size === listings.length) {
      setSelectedIds(new Set())
    } else {
      setSelectedIds(new Set(listings.map((i) => i.listing!.id)))
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      <h2 className="text-xl font-semibold text-gray-900 mb-6">Export Manager</h2>

      {latestBatch && (
        <BatchStatusBanner batch={latestBatch} onDismiss={() => setLatestBatchId(null)} />
      )}

      {/* Ready to export */}
      <div className="bg-white rounded-lg border border-gray-200 mb-6">
        <div className="px-4 py-3 border-b border-gray-100 flex items-center justify-between">
          <h3 className="text-sm font-semibold text-gray-700">
            Ready to Export ({listings.length})
          </h3>
          {selectedIds.size > 0 && (
            <button
              onClick={() => exportMutation.mutate()}
              disabled={exportMutation.isPending}
              className="flex items-center gap-2 px-3 py-1.5 text-sm bg-brand-600 text-white rounded-lg hover:bg-brand-700 disabled:opacity-50"
            >
              {exportMutation.isPending ? (
                <Loader2 size={14} className="animate-spin" />
              ) : (
                <Download size={14} />
              )}
              Export {selectedIds.size} listing{selectedIds.size !== 1 ? 's' : ''}
            </button>
          )}
        </div>

        {listings.length === 0 ? (
          <p className="text-sm text-gray-400 text-center py-8">
            No items ready to export. Complete AI analysis and listing generation first.
          </p>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100">
                <th className="px-4 py-2 text-left">
                  <input
                    type="checkbox"
                    checked={selectedIds.size === listings.length && listings.length > 0}
                    onChange={toggleAll}
                    className="rounded"
                  />
                </th>
                <th className="px-4 py-2 text-left text-xs text-gray-500 font-medium">Title</th>
                <th className="px-4 py-2 text-left text-xs text-gray-500 font-medium">Price</th>
                <th className="px-4 py-2 text-left text-xs text-gray-500 font-medium">Category</th>
                <th className="px-4 py-2 text-left text-xs text-gray-500 font-medium">Edited</th>
              </tr>
            </thead>
            <tbody>
              {listings.map((item) => {
                const l = item.listing!
                return (
                  <tr key={item.id} className="border-b border-gray-50 hover:bg-gray-50">
                    <td className="px-4 py-2">
                      <input
                        type="checkbox"
                        checked={selectedIds.has(l.id)}
                        onChange={(e) => {
                          const next = new Set(selectedIds)
                          if (e.target.checked) next.add(l.id)
                          else next.delete(l.id)
                          setSelectedIds(next)
                        }}
                        className="rounded"
                      />
                    </td>
                    <td className="px-4 py-2 font-medium text-gray-900 max-w-xs truncate">
                      {l.generated_title}
                    </td>
                    <td className="px-4 py-2 text-gray-700">
                      {formatCurrency(l.generated_price)}
                    </td>
                    <td className="px-4 py-2 text-gray-500">{l.category}</td>
                    <td className="px-4 py-2">
                      {l.user_edited && (
                        <span className="text-xs text-amber-600 bg-amber-50 px-1.5 py-0.5 rounded">
                          Edited
                        </span>
                      )}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        )}
      </div>

      {/* Export history */}
      {(batchHistory?.items.length ?? 0) > 0 && (
        <div className="bg-white rounded-lg border border-gray-200">
          <div className="px-4 py-3 border-b border-gray-100">
            <h3 className="text-sm font-semibold text-gray-700">Export History</h3>
          </div>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100">
                <th className="px-4 py-2 text-left text-xs text-gray-500 font-medium">Date</th>
                <th className="px-4 py-2 text-left text-xs text-gray-500 font-medium">Rows</th>
                <th className="px-4 py-2 text-left text-xs text-gray-500 font-medium">Status</th>
                <th className="px-4 py-2"></th>
              </tr>
            </thead>
            <tbody>
              {batchHistory?.items.map((batch) => (
                <BatchRow key={batch.id} batch={batch} />
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

function BatchRow({ batch }: { batch: ExportBatch }) {
  return (
    <tr className="border-b border-gray-50 hover:bg-gray-50">
      <td className="px-4 py-2 text-gray-600">{formatDistanceToNow(batch.created_at)}</td>
      <td className="px-4 py-2 text-gray-700">{batch.row_count} listings</td>
      <td className="px-4 py-2">
        {batch.status === 'completed' && (
          <span className="flex items-center gap-1 text-green-600 text-xs">
            <CheckCircle2 size={12} /> Completed
          </span>
        )}
        {batch.status === 'failed' && (
          <span className="flex items-center gap-1 text-red-600 text-xs">
            <XCircle size={12} /> Failed
          </span>
        )}
        {batch.status === 'pending' && (
          <span className="flex items-center gap-1 text-yellow-600 text-xs">
            <Loader2 size={12} className="animate-spin" /> Processing
          </span>
        )}
      </td>
      <td className="px-4 py-2 text-right">
        {batch.status === 'completed' && (
          <a
            href={exportsApi.downloadUrl(batch.id)}
            download
            className="text-xs text-brand-600 hover:text-brand-700 flex items-center gap-1 justify-end"
          >
            <Download size={12} /> Download
          </a>
        )}
      </td>
    </tr>
  )
}

function BatchStatusBanner({
  batch,
  onDismiss,
}: {
  batch: ExportBatch
  onDismiss: () => void
}) {
  return (
    <div
      className={`mb-4 p-3 rounded-lg border text-sm flex items-center justify-between ${
        batch.status === 'completed'
          ? 'bg-green-50 border-green-200 text-green-700'
          : batch.status === 'failed'
          ? 'bg-red-50 border-red-200 text-red-700'
          : 'bg-yellow-50 border-yellow-200 text-yellow-700'
      }`}
    >
      <div className="flex items-center gap-2">
        {batch.status === 'completed' && (
          <>
            <CheckCircle2 size={16} />
            Export ready — {batch.row_count} listings
          </>
        )}
        {batch.status === 'failed' && (
          <>
            <XCircle size={16} /> Export failed
          </>
        )}
        {batch.status === 'pending' && (
          <>
            <Loader2 size={16} className="animate-spin" /> Generating export…
          </>
        )}
      </div>
      <div className="flex items-center gap-3">
        {batch.status === 'completed' && (
          <a
            href={exportsApi.downloadUrl(batch.id)}
            download
            className="flex items-center gap-1 underline"
          >
            <Download size={14} /> Download
          </a>
        )}
        <button onClick={onDismiss} className="opacity-60 hover:opacity-100">
          ×
        </button>
      </div>
    </div>
  )
}
