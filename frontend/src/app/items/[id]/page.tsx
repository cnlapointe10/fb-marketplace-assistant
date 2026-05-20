'use client'

import { useParams } from 'next/navigation'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import Link from 'next/link'
import { itemsApi, photoUrl } from '@/lib/api'
import { StatusBadge } from '@/components/items/StatusBadge'
import { DealScoreCard } from '@/components/analysis/DealScoreCard'
import { PricingWidget } from '@/components/analysis/PricingWidget'
import { Loader2, Zap, Edit, Trash2 } from 'lucide-react'
import { useRouter } from 'next/navigation'

export default function ItemDetailPage() {
  const { id } = useParams<{ id: string }>()
  const router = useRouter()
  const qc = useQueryClient()

  const { data: item, isLoading } = useQuery({
    queryKey: ['item', id],
    queryFn: () => itemsApi.get(id),
    refetchInterval: (query) => {
      const status = query.state.data?.status
      if (status === 'processing') return 3000
      return false
    },
  })

  const analyzeMutation = useMutation({
    mutationFn: () => itemsApi.triggerAnalysis(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['item', id] }),
  })

  const deleteMutation = useMutation({
    mutationFn: () => itemsApi.delete(id),
    onSuccess: () => router.push('/items'),
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 size={24} className="animate-spin text-gray-400" />
      </div>
    )
  }

  if (!item) return <p className="text-gray-500">Item not found.</p>

  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-xl font-semibold text-gray-900">
            {item.extracted_title || 'Untitled Item'}
          </h2>
          <div className="flex items-center gap-3 mt-1">
            <StatusBadge status={item.status} />
            {item.extracted_brand && (
              <span className="text-sm text-gray-500">{item.extracted_brand}</span>
            )}
            {item.extracted_model && (
              <span className="text-sm text-gray-400">{item.extracted_model}</span>
            )}
          </div>
        </div>
        <div className="flex gap-2">
          {item.status !== 'processing' && (
            <button
              onClick={() => analyzeMutation.mutate()}
              disabled={analyzeMutation.isPending}
              className="flex items-center gap-2 px-3 py-1.5 text-sm border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
            >
              {analyzeMutation.isPending ? (
                <Loader2 size={14} className="animate-spin" />
              ) : (
                <Zap size={14} />
              )}
              Run AI Analysis
            </button>
          )}
          {item.listing && (
            <Link
              href={`/items/${id}/listing`}
              className="flex items-center gap-2 px-3 py-1.5 text-sm bg-brand-600 text-white rounded-lg hover:bg-brand-700"
            >
              <Edit size={14} />
              Edit Listing
            </Link>
          )}
          <button
            onClick={() => {
              if (confirm('Delete this item?')) deleteMutation.mutate()
            }}
            className="p-1.5 text-gray-400 hover:text-red-500 border border-gray-200 rounded-lg"
          >
            <Trash2 size={14} />
          </button>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-6">
        {/* Photos */}
        <div className="col-span-2">
          {item.photos.length > 0 ? (
            <div className="grid grid-cols-3 gap-2">
              {item.photos.map((photo) => (
                <img
                  key={photo.id}
                  src={photoUrl(photo.processed_path || photo.file_path)}
                  alt={photo.original_filename}
                  className="w-full aspect-square object-cover rounded-lg border border-gray-100"
                />
              ))}
            </div>
          ) : (
            <div className="aspect-video bg-gray-100 rounded-lg flex items-center justify-center">
              <p className="text-sm text-gray-400">No photos</p>
            </div>
          )}

          {item.raw_description && (
            <div className="mt-4 p-4 bg-gray-50 rounded-lg">
              <p className="text-xs font-medium text-gray-500 mb-1">Description</p>
              <p className="text-sm text-gray-700 whitespace-pre-line">{item.raw_description}</p>
            </div>
          )}
        </div>

        {/* Analysis sidebar */}
        <div className="space-y-4">
          {item.analysis ? (
            <>
              <DealScoreCard score={item.analysis.deal_score} confidence={item.analysis.confidence_score} />
              <PricingWidget analysis={item.analysis} />
            </>
          ) : (
            <div className="bg-gray-50 rounded-lg p-4 text-center">
              <p className="text-sm text-gray-500">No analysis yet.</p>
              <button
                onClick={() => analyzeMutation.mutate()}
                className="mt-2 text-xs text-brand-600 hover:text-brand-700"
              >
                Run AI Analysis →
              </button>
            </div>
          )}

          {item.extracted_condition && (
            <div className="bg-white border border-gray-200 rounded-lg p-3">
              <p className="text-xs font-medium text-gray-500 mb-1">Condition</p>
              <p className="text-sm text-gray-900 capitalize">
                {item.extracted_condition.replace('_', ' ')}
              </p>
            </div>
          )}

          {item.estimated_category && (
            <div className="bg-white border border-gray-200 rounded-lg p-3">
              <p className="text-xs font-medium text-gray-500 mb-1">Category</p>
              <p className="text-sm text-gray-900">{item.estimated_category}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
