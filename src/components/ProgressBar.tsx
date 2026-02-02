interface ProgressBarProps {
  progress: number
  className?: string
  height?: 'sm' | 'md' | 'lg'
  showLabel?: boolean
}

const ProgressBar = ({ 
  progress, 
  className = '', 
  height = 'md',
  showLabel = false 
}: ProgressBarProps) => {
  const heights = {
    sm: 'h-1',
    md: 'h-2',
    lg: 'h-3',
  }

  const clampedProgress = Math.min(100, Math.max(0, progress))

  return (
    <div className={className}>
      <div className={`w-full bg-gray-200 rounded-full overflow-hidden ${heights[height]}`}>
        <div
          className="h-full bg-gradient-to-r from-primary-500 to-primary-600 transition-all duration-500 ease-out"
          style={{ width: `${clampedProgress}%` }}
        />
      </div>
      {showLabel && (
        <p className="text-xs text-gray-600 mt-1">
          {Math.round(clampedProgress)}% complete
        </p>
      )}
    </div>
  )
}

export default ProgressBar
