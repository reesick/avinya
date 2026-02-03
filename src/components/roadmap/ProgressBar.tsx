interface ProgressBarProps {
  value: number
}

const ProgressBar = ({ value }: ProgressBarProps) => {
  return (
    <div className="w-full bg-gray-200 rounded-full h-2">
      <div
        className="bg-primary-600 h-2 rounded-full transition-all"
        style={{ width: `${value}%` }}
      />
    </div>
  )
}

export default ProgressBar
