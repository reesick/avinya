import ProgressBar from './ProgressBar'

interface RoadmapCardProps {
  title: string
  description: string
  progress: number
  totalVideos: number
  estimatedHours: number
}

const RoadmapCard = ({ title, description, progress, totalVideos, estimatedHours }: RoadmapCardProps) => {
  return (
    <div className="bg-white border border-gray-200 rounded-xl p-4">
      <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
      <p className="text-sm text-gray-600 mb-3">{description}</p>
      <ProgressBar value={progress} />
      <div className="flex justify-between text-xs text-gray-500 mt-2">
        <span>{progress}% complete</span>
        <span>{totalVideos} videos · {estimatedHours} hrs</span>
      </div>
    </div>
  )
}

export default RoadmapCard
