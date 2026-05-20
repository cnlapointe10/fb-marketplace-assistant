import clsx from 'clsx'

interface DealScoreCardProps {
  score: number | null
  confidence: number | null
}

function scoreColor(score: number): string {
  if (score >= 7) return 'text-green-600 bg-green-50'
  if (score >= 4) return 'text-yellow-600 bg-yellow-50'
  return 'text-red-600 bg-red-50'
}

function scoreLabel(score: number): string {
  if (score >= 8) return 'Excellent Deal'
  if (score >= 6) return 'Good Deal'
  if (score >= 4) return 'Fair Deal'
  if (score >= 2) return 'Weak Deal'
  return 'Pass'
}

export function DealScoreCard({ score, confidence }: DealScoreCardProps) {
  if (score === null) return null

  const colorClass = scoreColor(score)

  return (
    <div className={clsx('rounded-lg p-4 border', colorClass)}>
      <div className="flex items-center justify-between mb-1">
        <p className="text-xs font-medium opacity-70">Deal Score</p>
        {confidence !== null && (
          <p className="text-xs opacity-60">
            {Math.round(confidence * 100)}% confidence
          </p>
        )}
      </div>
      <div className="flex items-end gap-2">
        <span className="text-3xl font-bold">{score.toFixed(1)}</span>
        <span className="text-sm opacity-60 mb-0.5">/10</span>
      </div>
      <p className="text-sm font-medium mt-1">{scoreLabel(score)}</p>

      <div className="mt-3 h-2 bg-black/10 rounded-full overflow-hidden">
        <div
          className="h-full bg-current rounded-full transition-all"
          style={{ width: `${(score / 10) * 100}%` }}
        />
      </div>
    </div>
  )
}
