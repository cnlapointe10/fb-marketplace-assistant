import type { DealAnalysis } from '@/lib/types'
import { formatCurrency } from '@/lib/utils'

export function PricingWidget({ analysis }: { analysis: DealAnalysis }) {
  const rows = [
    { label: 'Market Value', value: analysis.estimated_market_value },
    { label: 'Listing Price', value: analysis.recommended_listing_price, highlight: true },
    { label: 'Est. Profit', value: analysis.estimated_profit },
    { label: 'Max Buy Price', value: analysis.max_buy_price },
  ]

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4">
      <p className="text-xs font-medium text-gray-500 mb-3">Pricing Estimate</p>
      <div className="space-y-2">
        {rows.map(({ label, value, highlight }) => (
          <div key={label} className="flex justify-between items-center">
            <span className="text-xs text-gray-500">{label}</span>
            <span
              className={`text-sm font-medium ${
                highlight ? 'text-brand-700' : 'text-gray-900'
              }`}
            >
              {formatCurrency(value)}
            </span>
          </div>
        ))}
      </div>
      {analysis.comp_count > 0 && (
        <p className="text-xs text-gray-400 mt-3">
          Based on {analysis.comp_count} comparable listing{analysis.comp_count !== 1 ? 's' : ''}
        </p>
      )}
      {analysis.reasoning && (
        <p className="text-xs text-gray-500 mt-2 border-t pt-2 leading-relaxed">
          {analysis.reasoning}
        </p>
      )}
    </div>
  )
}
