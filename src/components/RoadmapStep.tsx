import { RoadmapStep as RoadmapStepType } from '../types'
import Card from './Card'
import Tag from './Tag'
import ProgressBar from './ProgressBar'
import { CheckCircle2, Circle, Clock } from 'lucide-react'

interface RoadmapStepProps {
  step: RoadmapStepType
  stepNumber: number
  isLast?: boolean
}

const RoadmapStep = ({ step, stepNumber, isLast = false }: RoadmapStepProps) => {
  return (
    <div className="flex gap-6">
      {/* Timeline indicator */}
      <div className="flex flex-col items-center">
        <div
          className={`w-12 h-12 rounded-full flex items-center justify-center ${
            step.isCompleted
              ? 'bg-green-500'
              : step.isActive
              ? 'bg-primary-600'
              : 'bg-gray-300'
          }`}
        >
          {step.isCompleted ? (
            <CheckCircle2 className="w-6 h-6 text-white" />
          ) : (
            <span className="text-white font-bold">{stepNumber}</span>
          )}
        </div>
        {!isLast && (
          <div
            className={`w-1 flex-1 min-h-[80px] ${
              step.isCompleted ? 'bg-green-300' : 'bg-gray-300'
            }`}
          />
        )}
      </div>

      {/* Content */}
      <Card
        className={`flex-1 p-6 mb-8 ${
          step.isActive ? 'ring-2 ring-primary-500' : ''
        }`}
      >
        <div className="flex items-start justify-between mb-3">
          <div className="flex-1">
            <h3 className="text-xl font-bold text-gray-900 mb-1">{step.title}</h3>
            <p className="text-gray-600">{step.description}</p>
          </div>
          {step.isActive && (
            <Tag variant="primary" className="ml-4">
              Current
            </Tag>
          )}
          {step.isCompleted && (
            <Tag variant="success" className="ml-4">
              Completed
            </Tag>
          )}
        </div>

        <div className="flex items-center gap-2 text-sm text-gray-500 mb-4">
          <Clock className="w-4 h-4" />
          <span>{step.estimatedTime}</span>
        </div>

        <div className="flex flex-wrap gap-2 mb-4">
          {step.topics.map(topic => (
            <Tag key={topic} variant="default" size="sm">
              {topic}
            </Tag>
          ))}
        </div>

        {step.isActive && !step.isCompleted && step.videos.length > 0 && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <div className="flex items-center justify-between text-sm mb-2">
              <span className="text-gray-600">Progress</span>
              <span className="font-medium text-gray-900">
                0 of {step.videos.length} videos
              </span>
            </div>
            <ProgressBar progress={0} height="sm" />
          </div>
        )}

        {step.isCompleted && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <div className="flex items-center gap-2 text-sm text-green-600">
              <CheckCircle2 className="w-4 h-4" />
              <span className="font-medium">All modules completed!</span>
            </div>
          </div>
        )}
      </Card>
    </div>
  )
}

export default RoadmapStep
