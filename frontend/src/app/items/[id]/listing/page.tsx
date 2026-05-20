'use client'

import { useParams } from 'next/navigation'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { itemsApi } from '@/lib/api'
import type { UpdateListingRequest, ListingCondition } from '@/lib/types'
import { Loader2, AlertTriangle, RefreshCw } from 'lucide-react'
import { useState } from 'react'

const schema = z.object({
  generated_title: z.string().max(80, 'Max 80 characters').min(1, 'Required'),
  generated_description: z.string().min(1, 'Required'),
  generated_price: z.coerce.number().positive('Must be positive'),
  category: z.string().min(1, 'Required'),
  condition: z.enum(['new', 'like_new', 'good', 'fair', 'poor']),
  shipping_notes: z.string().optional(),
  pickup_notes: z.string().optional(),
})

type FormValues = z.infer<typeof schema>

const CONDITIONS: { value: ListingCondition; label: string }[] = [
  { value: 'new', label: 'New' },
  { value: 'like_new', label: 'Like New' },
  { value: 'good', label: 'Good' },
  { value: 'fair', label: 'Fair' },
  { value: 'poor', label: 'Poor' },
]

export default function ListingEditorPage() {
  const { id } = useParams<{ id: string }>()
  const qc = useQueryClient()
  const [regenerating, setRegenerating] = useState(false)

  const { data: item, isLoading } = useQuery({
    queryKey: ['item', id],
    queryFn: () => itemsApi.get(id),
  })

  const listing = item?.listing

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors, isDirty },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    values: listing
      ? {
          generated_title: listing.generated_title,
          generated_description: listing.generated_description,
          generated_price: parseFloat(listing.generated_price),
          category: listing.category,
          condition: listing.condition,
          shipping_notes: listing.shipping_notes ?? '',
          pickup_notes: listing.pickup_notes ?? '',
        }
      : undefined,
  })

  const titleValue = watch('generated_title') ?? ''

  const updateMutation = useMutation({
    mutationFn: (data: UpdateListingRequest) => itemsApi.updateListing(id, data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['item', id] }),
  })

  const regenerateMutation = useMutation({
    mutationFn: () => itemsApi.regenerateListing(id, true),
    onSuccess: () => {
      setRegenerating(true)
      qc.invalidateQueries({ queryKey: ['item', id] })
    },
  })

  const onSubmit = (data: FormValues) => {
    updateMutation.mutate({
      generated_title: data.generated_title,
      generated_description: data.generated_description,
      generated_price: data.generated_price,
      category: data.category,
      condition: data.condition as ListingCondition,
      shipping_notes: data.shipping_notes || undefined,
      pickup_notes: data.pickup_notes || undefined,
    })
  }

  if (isLoading) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 size={24} className="animate-spin text-gray-400" />
      </div>
    )
  }

  if (!listing) {
    return (
      <div className="max-w-2xl mx-auto text-center py-20">
        <p className="text-sm text-gray-500">No listing generated yet.</p>
        <button
          onClick={() => itemsApi.regenerateListing(id, false).then(() => qc.invalidateQueries({ queryKey: ['item', id] }))}
          className="mt-3 text-sm text-brand-600 hover:text-brand-700"
        >
          Generate Listing →
        </button>
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-gray-900">Edit Listing</h2>
        <button
          onClick={() => {
            if (confirm('This will discard your edits and regenerate the listing with AI. Continue?')) {
              regenerateMutation.mutate()
            }
          }}
          disabled={regenerateMutation.isPending}
          className="flex items-center gap-2 px-3 py-1.5 text-sm text-gray-600 border border-gray-200 rounded-lg hover:bg-gray-50"
        >
          {regenerateMutation.isPending ? (
            <Loader2 size={14} className="animate-spin" />
          ) : (
            <RefreshCw size={14} />
          )}
          Regenerate with AI
        </button>
      </div>

      {listing.user_edited && (
        <div className="mb-4 flex items-center gap-2 p-3 bg-amber-50 border border-amber-200 rounded-lg text-sm text-amber-700">
          <AlertTriangle size={14} />
          This listing has been manually edited. AI re-runs will not overwrite your changes unless
          you click "Regenerate with AI".
        </div>
      )}

      <form onSubmit={handleSubmit(onSubmit)} className="bg-white rounded-lg border border-gray-200 p-6 space-y-5">
        {/* Title */}
        <div>
          <div className="flex justify-between items-center mb-1">
            <label className="text-sm font-medium text-gray-700">Title</label>
            <span className={`text-xs ${titleValue.length > 75 ? 'text-red-500' : 'text-gray-400'}`}>
              {titleValue.length}/80
            </span>
          </div>
          <input
            {...register('generated_title')}
            className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
          {errors.generated_title && (
            <p className="text-xs text-red-500 mt-1">{errors.generated_title.message}</p>
          )}
        </div>

        {/* Price + Condition */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Price ($)</label>
            <input
              type="number"
              step="0.01"
              {...register('generated_price')}
              className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
            {errors.generated_price && (
              <p className="text-xs text-red-500 mt-1">{errors.generated_price.message}</p>
            )}
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Condition</label>
            <select
              {...register('condition')}
              className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500"
            >
              {CONDITIONS.map((c) => (
                <option key={c.value} value={c.value}>{c.label}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Category */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
          <input
            {...register('category')}
            className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
        </div>

        {/* Description */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
          <textarea
            rows={6}
            {...register('generated_description')}
            className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-brand-500"
          />
          {errors.generated_description && (
            <p className="text-xs text-red-500 mt-1">{errors.generated_description.message}</p>
          )}
        </div>

        {/* Notes */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Shipping Notes
            </label>
            <input
              {...register('shipping_notes')}
              placeholder="Shipping available…"
              className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Pickup Notes
            </label>
            <input
              {...register('pickup_notes')}
              placeholder="Local pickup in…"
              className="w-full px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>
        </div>

        <div className="flex gap-3 pt-2 border-t border-gray-100">
          <button
            type="submit"
            disabled={updateMutation.isPending || !isDirty}
            className="flex items-center gap-2 px-4 py-2 bg-brand-600 text-white text-sm font-medium rounded-lg hover:bg-brand-700 disabled:opacity-50"
          >
            {updateMutation.isPending && <Loader2 size={14} className="animate-spin" />}
            Save Changes
          </button>
          {updateMutation.isSuccess && (
            <p className="text-sm text-green-600 self-center">Saved</p>
          )}
        </div>
      </form>
    </div>
  )
}
