import { useLearning } from '../contexts/LearningContext'
import RoadmapStep from '../components/RoadmapStep'
import Card from '../components/Card'
import ProgressBar from '../components/ProgressBar'
import { Target, Trophy } from 'lucide-react'

const RoadmapPage = () => {
  const { roadmap, userProfile } = useLearning()

  const completedSteps = roadmap.filter(step => step.isCompleted).length
  const totalSteps = roadmap.length
  const progress = (completedSteps / totalSteps) * 100

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Your Learning Roadmap</h1>
        <p className="text-gray-600">
          Follow this personalized path to achieve your goals
        </p>
      </div>

      {/* Progress Overview */}
      <Card className="p-6 bg-gradient-to-br from-primary-50 to-blue-50">
        <div className="flex items-start gap-4">
          <div className="w-12 h-12 rounded-lg bg-primary-600 flex items-center justify-center flex-shrink-0">
            <Target className="w-6 h-6 text-white" />
          </div>
          <div className="flex-1">
            <h2 className="text-lg font-semibold text-gray-900 mb-2">
              Overall Progress
            </h2>
            <ProgressBar progress={progress} height="lg" showLabel />
            <p className="text-sm text-gray-600 mt-3">
              {completedSteps} of {totalSteps} milestones completed
            </p>
          </div>
        </div>
      </Card>

      {/* Goals */}
      {userProfile?.goals && userProfile.goals.length > 0 && (
        <Card className="p-6">
          <div className="flex items-center gap-2 mb-4">
            <Trophy className="w-5 h-5 text-yellow-600" />
            <h3 className="text-lg font-semibold text-gray-900">Your Goals</h3>
          </div>
          <div className="flex flex-wrap gap-2">
            {userProfile.goals.map(goal => (
              <span
                key={goal}
                className="px-3 py-1 bg-yellow-100 text-yellow-800 rounded-full text-sm font-medium"
              >
                {goal}
              </span>
            ))}
          </div>
        </Card>
      )}

      {/* Roadmap Steps */}
      <div className="relative">
        {roadmap.map((step, index) => (
          <RoadmapStep
            key={step.id}
            step={step}
            stepNumber={index + 1}
            isLast={index === roadmap.length - 1}
          />
        ))}
      </div>
    </div>
  )
}

export default RoadmapPage
