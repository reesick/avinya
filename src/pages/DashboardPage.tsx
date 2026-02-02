import { useNavigate } from 'react-router-dom'
import { useLearning } from '../contexts/LearningContext'
import Card from '../components/Card'
import Button from '../components/Button'
import StatCard from '../components/StatCard'
import Tag from '../components/Tag'
import { Play, Clock, Target, Flame, TrendingUp } from 'lucide-react'
import { useEffect } from 'react'

const DashboardPage = () => {
  const navigate = useNavigate()
  const { userProfile, recommendations, analytics } = useLearning()

  useEffect(() => {
    if (!userProfile) {
      navigate('/onboarding')
    }
  }, [userProfile, navigate])

  if (!userProfile) return null

  return (
    <div className="space-y-8">
      {/* Continue Learning Section */}
      <Card className="bg-gradient-to-br from-primary-600 to-primary-800 text-white p-8">
        <div className="flex items-center justify-between">
          <div className="flex-1">
            <h2 className="text-2xl font-bold mb-2">Continue where you left off</h2>
            <p className="text-primary-100 mb-4">
              Pick up your React Hooks course
            </p>
            <div className="flex items-center gap-4 mb-4">
              <div className="flex items-center gap-2 text-sm">
                <Clock className="w-4 h-4" />
                <span>20 min remaining</span>
              </div>
              <div className="flex items-center gap-2 text-sm">
                <Target className="w-4 h-4" />
                <span>70% complete</span>
              </div>
            </div>
            <Button
              variant="secondary"
              onClick={() => navigate('/video/vid-1')}
              className="flex items-center gap-2"
            >
              <Play className="w-4 h-4" />
              Continue Learning
            </Button>
          </div>
          <div className="hidden md:block">
            <div className="w-48 h-48 bg-white/10 rounded-2xl backdrop-blur-sm"></div>
          </div>
        </div>
      </Card>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Learning Streak"
          value={analytics.learningStreak}
          icon={Flame}
          color="warning"
          trend={{ value: 12, label: 'vs last week', isPositive: true }}
        />
        <StatCard
          title="Quiz Accuracy"
          value={`${Math.round(analytics.averageQuizScore)}%`}
          icon={Target}
          color="success"
          trend={{ value: 5, label: 'improvement', isPositive: true }}
        />
        <StatCard
          title="Hours Learned"
          value={analytics.totalHoursLearned.toFixed(1)}
          icon={Clock}
          color="primary"
        />
        <StatCard
          title="Completion Rate"
          value={`${Math.round((analytics.completedVideos / analytics.totalVideos) * 100)}%`}
          icon={TrendingUp}
          color="success"
        />
      </div>

      {/* Recommended Videos */}
      <div>
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Recommended for you</h2>
            <p className="text-gray-600">Based on your interests and goals</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {recommendations.map(video => (
            <Card
              key={video.id}
              hover
              onClick={() => navigate(`/video/${video.id}`)}
              className="overflow-hidden"
            >
              <div className="aspect-video bg-gradient-to-br from-gray-200 to-gray-300 flex items-center justify-center">
                <Play className="w-12 h-12 text-gray-400" />
              </div>
              <div className="p-4">
                <div className="flex items-center gap-2 mb-2">
                  <Tag variant="primary" size="sm">
                    {video.topic}
                  </Tag>
                  <Tag size="sm">{video.difficulty}</Tag>
                </div>
                <h3 className="font-semibold text-gray-900 mb-1 line-clamp-2">
                  {video.title}
                </h3>
                <p className="text-sm text-gray-600 line-clamp-2 mb-3">
                  {video.description}
                </p>
                <div className="flex items-center gap-2 text-sm text-gray-500">
                  <Clock className="w-4 h-4" />
                  <span>{Math.round(video.duration / 60)} min</span>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </div>
    </div>
  )
}

export default DashboardPage
