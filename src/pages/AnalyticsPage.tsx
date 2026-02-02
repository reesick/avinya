import { useLearning } from '../contexts/LearningContext'
import Card from '../components/Card'
import StatCard from '../components/StatCard'
import { BarChart3, TrendingUp, Clock, Target, Award } from 'lucide-react'

const AnalyticsPage = () => {
  const { analytics } = useLearning()

  const maxHours = Math.max(...analytics.timeSpentPerTopic.map(t => t.hours))

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Learning Analytics</h1>
        <p className="text-gray-600">Track your progress and insights</p>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Hours"
          value={analytics.totalHoursLearned.toFixed(1)}
          icon={Clock}
          color="primary"
        />
        <StatCard
          title="Avg Quiz Score"
          value={`${Math.round(analytics.averageQuizScore)}%`}
          icon={Target}
          color="success"
        />
        <StatCard
          title="Current Streak"
          value={analytics.learningStreak}
          icon={Award}
          color="warning"
        />
        <StatCard
          title="Videos Completed"
          value={`${analytics.completedVideos}/${analytics.totalVideos}`}
          icon={TrendingUp}
          color="primary"
        />
      </div>

      {/* Time Spent Per Topic */}
      <Card className="p-6">
        <div className="flex items-center gap-2 mb-6">
          <BarChart3 className="w-5 h-5 text-primary-600" />
          <h2 className="text-xl font-semibold text-gray-900">Time Spent by Topic</h2>
        </div>
        
        <div className="space-y-4">
          {analytics.timeSpentPerTopic.map(item => (
            <div key={item.topic}>
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium text-gray-900">{item.topic}</span>
                <span className="text-sm text-gray-600">{item.hours.toFixed(1)} hours</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div
                  className="bg-gradient-to-r from-primary-500 to-primary-600 h-3 rounded-full transition-all duration-500"
                  style={{ width: `${(item.hours / maxHours) * 100}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </Card>

      {/* Quiz Score Trend */}
      <Card className="p-6">
        <div className="flex items-center gap-2 mb-6">
          <TrendingUp className="w-5 h-5 text-green-600" />
          <h2 className="text-xl font-semibold text-gray-900">Quiz Performance Trend</h2>
        </div>

        <div className="h-64 flex items-end justify-between gap-2">
          {analytics.quizScoreTrend.map((item, index) => {
            const height = (item.score / 100) * 100
            return (
              <div key={index} className="flex-1 flex flex-col items-center gap-2">
                <div className="w-full flex flex-col justify-end h-48">
                  <div
                    className="w-full bg-gradient-to-t from-green-500 to-green-400 rounded-t-lg transition-all duration-500 hover:from-green-600 hover:to-green-500 relative group"
                    style={{ height: `${height}%` }}
                  >
                    <span className="absolute -top-8 left-1/2 -translate-x-1/2 text-sm font-semibold text-gray-900 opacity-0 group-hover:opacity-100 transition-opacity">
                      {item.score}%
                    </span>
                  </div>
                </div>
                <span className="text-xs text-gray-600 rotate-0">
                  {item.date.split('-').slice(1).join('/')}
                </span>
              </div>
            )
          })}
        </div>
      </Card>

      {/* Insights */}
      <Card className="p-6 bg-gradient-to-br from-purple-50 to-pink-50">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Insights</h2>
        <div className="space-y-3">
          <div className="flex items-start gap-3">
            <div className="w-2 h-2 bg-purple-600 rounded-full mt-2"></div>
            <p className="text-gray-700">
              You're on a <strong>{analytics.learningStreak}-day streak</strong>! Keep it up!
            </p>
          </div>
          <div className="flex items-start gap-3">
            <div className="w-2 h-2 bg-purple-600 rounded-full mt-2"></div>
            <p className="text-gray-700">
              Your quiz scores have improved by <strong>25%</strong> over the last week
            </p>
          </div>
          <div className="flex items-start gap-3">
            <div className="w-2 h-2 bg-purple-600 rounded-full mt-2"></div>
            <p className="text-gray-700">
              You've spent the most time on <strong>{analytics.timeSpentPerTopic[0]?.topic}</strong>
            </p>
          </div>
        </div>
      </Card>
    </div>
  )
}

export default AnalyticsPage
