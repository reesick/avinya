import { useState, useEffect } from 'react'
import { ArrowUpRight, ArrowDownRight, Clock, AlertCircle, CheckCircle2, TrendingUp, Minus, ChevronRight, Flame, Target } from 'lucide-react'
import { progressService, ProgressOverview, TopicTime, QuizTrend, SkillProgress } from '../services/progressService'

const AnalyticsPage = () => {
  const [overview, setOverview] = useState<ProgressOverview | null>(null)
  const [topicTime, setTopicTime] = useState<TopicTime[]>([])
  const [quizTrend, setQuizTrend] = useState<QuizTrend[]>([])
  const [skillProgress, setSkillProgress] = useState<SkillProgress[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadProgressData()
  }, [])

  const loadProgressData = async () => {
    try {
      setLoading(true)
      const [overviewData, topicData, quizData, skillData] = await Promise.all([
        progressService.getProgressOverview(),
        progressService.getTimeByTopic(),
        progressService.getQuizTrend(10),
        progressService.getSkillProgress(),
      ])
      
      setOverview(overviewData)
      setTopicTime(topicData)
      setQuizTrend(quizData)
      setSkillProgress(skillData)
    } catch (error) {
      console.error('Error loading progress data:', error)
    } finally {
      setLoading(false)
    }
  }

  // Generate personalized insight
  const getInsight = () => {
    if (!overview) return null
    
    const { current_streak_days, average_quiz_score, completion_percentage } = overview
    
    if (current_streak_days >= 7 && average_quiz_score >= 80) {
      return { message: "You're on fire! Keep this momentum going.", type: 'success' }
    }
    if (current_streak_days < 3 && completion_percentage < 50) {
      return { message: "Consistency is the key. Start small—just 15 minutes today.", type: 'gentle' }
    }
    if (average_quiz_score < 60) {
      return { message: "Struggling with quizzes? Try reviewing before testing yourself.", type: 'guidance' }
    }
    if (current_streak_days >= 3) {
      return { message: `${current_streak_days} days strong. You're building a real habit.`, type: 'success' }
    }
    return { message: "You're making progress. Small steps add up.", type: 'neutral' }
  }

  const getSkillLevel = (proficiency: number): { label: string; color: string } => {
    if (proficiency >= 80) return { label: 'Strong', color: 'text-emerald-400' }
    if (proficiency >= 50) return { label: 'Improving', color: 'text-blue-400' }
    return { label: 'Beginner', color: 'text-slate-400' }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <div className="w-12 h-12 border-3 border-gray-300 border-t-gray-500 rounded-full animate-spin mx-auto mb-3"></div>
          <p className="text-sm text-gray-500">Loading your progress...</p>
        </div>
      </div>
    )
  }

  if (!overview) {
    return (
      <div className="max-w-2xl mx-auto text-center py-24 px-6">
        <div className="w-16 h-16 rounded-full bg-gray-100 border border-gray-200 flex items-center justify-center mx-auto mb-4">
          <AlertCircle className="w-8 h-8 text-gray-500" />
        </div>
        <h3 className="text-xl font-semibold text-gray-900 mb-2">Nothing to show yet</h3>
        <p className="text-gray-600 mb-6">Watch your first video or complete a quiz to see your learning patterns.</p>
        <button className="px-5 py-2 rounded-lg bg-gray-800 hover:bg-gray-700 text-white text-sm font-medium transition-colors">
          Explore Courses
        </button>
      </div>
    )
  }

  const insight = getInsight()
  const weekTrend = quizTrend.length >= 2 
    ? quizTrend[quizTrend.length - 1].score - quizTrend[0].score 
    : 0

  return (
    <div className="max-w-7xl space-y-6">
      {/* Insight Header - Compact & Personal */}
      <div className="bg-white rounded-lg border border-gray-200 p-5 border-l-4 border-gray-600">
        <div className="flex items-start gap-3">
          <div className="mt-0.5">
            {insight?.type === 'success' && <CheckCircle2 className="w-5 h-5 text-green-600" />}
            {insight?.type === 'gentle' && <AlertCircle className="w-5 h-5 text-yellow-600" />}
            {insight?.type === 'guidance' && <TrendingUp className="w-5 h-5 text-blue-600" />}
            {insight?.type === 'neutral' && <Minus className="w-5 h-5 text-gray-600" />}
          </div>
          <div className="flex-1">
            <p className="text-base text-gray-900 font-medium leading-relaxed">{insight?.message}</p>
          </div>
        </div>
      </div>

      {/* Asymmetric Metric Grid */}
      <div className="grid grid-cols-12 gap-4">
        {/* Completion Rate - Dominant */}
        <div className="col-span-12 md:col-span-7 bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-start justify-between mb-4">
            <div>
              <p className="text-sm text-gray-600 mb-1">Course Progress</p>
              <div className="flex items-baseline gap-2">
                <h2 className="text-4xl font-bold text-gray-900 tracking-tight">{overview.completion_percentage}%</h2>
                <span className="text-sm text-gray-500">{overview.completed_videos}/{overview.total_videos} videos</span>
              </div>
            </div>
            <div className="px-3 py-1 rounded-md bg-gray-100 text-xs font-medium text-gray-700">
              {overview.completion_percentage >= 70 ? 'Strong pace' : overview.completion_percentage >= 40 ? 'On track' : 'Just started'}
            </div>
          </div>
          
          {/* Progress Bar */}
          <div className="relative h-3 bg-gray-200 rounded-full overflow-hidden">
            <div 
              className="absolute inset-y-0 left-0 bg-gray-800 rounded-full transition-all duration-700"
              style={{ width: `${overview.completion_percentage}%` }}
            >
              <div className="absolute inset-0 bg-gradient-to-r from-transparent to-white/20"></div>
            </div>
          </div>
          
          <p className="text-xs text-gray-500 mt-3">
            {overview.completion_percentage < 100 
              ? `${100 - overview.completion_percentage}% remaining to complete this learning path` 
              : 'Learning path completed! Explore new topics.'}
          </p>
        </div>

        {/* Secondary Metrics - Compact */}
        <div className="col-span-12 md:col-span-5 space-y-4">
          <div className="bg-white rounded-lg border border-gray-200 p-4">
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm text-gray-600">Watch Time</p>
              <Clock className="w-4 h-4 text-gray-500" />
            </div>
            <p className="text-2xl font-bold text-gray-900">{overview.total_watch_time_hours}h</p>
            <p className="text-xs text-gray-500 mt-1">Total learning time</p>
          </div>

          <div className="bg-white rounded-lg border border-gray-200 p-4">
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm text-gray-600">Quiz Average</p>
              {weekTrend > 0 ? (
                <ArrowUpRight className="w-4 h-4 text-green-600" />
              ) : weekTrend < 0 ? (
                <ArrowDownRight className="w-4 h-4 text-red-600" />
              ) : (
                <Minus className="w-4 h-4 text-gray-500" />
              )}
            </div>
            <div className="flex items-baseline gap-2">
              <p className="text-2xl font-bold text-gray-900">{overview.average_quiz_score}%</p>
              {weekTrend !== 0 && (
                <span className={`text-xs font-medium ${weekTrend > 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {weekTrend > 0 ? '+' : ''}{weekTrend}%
                </span>
              )}
            </div>
            <p className="text-xs text-gray-500 mt-1">
              {overview.average_quiz_score >= 80 ? 'Excellent retention' : overview.average_quiz_score >= 60 ? 'Good progress' : 'Review might help'}
            </p>
          </div>
        </div>
      </div>

      {/* Focus Areas - Diagnostic Panel */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-lg font-semibold text-gray-900">Focus Areas</h2>
          <p className="text-xs text-gray-500">Where you spend time</p>
        </div>

        {topicTime.length > 0 ? (
          <div className="space-y-5">
            {topicTime.map((topic, idx) => {
              const isWeak = idx === topicTime.length - 1 && topicTime.length > 1
              return (
                <div key={topic.topic} className="group">
                  <div className="flex items-baseline justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span className="font-medium text-gray-900">{topic.topic}</span>
                      {isWeak && (
                        <span className="text-xs px-2 py-0.5 rounded bg-yellow-50 text-yellow-700 border border-yellow-200">
                          Needs practice
                        </span>
                      )}
                    </div>
                    <span className="text-sm font-semibold text-gray-700">{topic.hours}h</span>
                  </div>
                  
                  <div className="relative h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div
                      className={`absolute inset-y-0 left-0 rounded-full transition-all duration-500 ${
                        idx === 0 ? 'bg-gray-800' : idx === 1 ? 'bg-gray-600' : 'bg-gray-400'
                      }`}
                      style={{ width: `${topic.percentage}%` }}
                    />
                  </div>

                  {isWeak && (
                    <p className="text-xs text-gray-500 mt-2 flex items-center gap-1">
                      <Target className="w-3 h-3" />
                      Suggested: Review fundamentals then take a quiz
                    </p>
                  )}
                </div>
              )
            })}
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500 text-sm">
            No learning history yet. Complete a video to see your focus areas.
          </div>
        )}
      </div>

      {/* Skill Mastery - Confidence Levels */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-6">Skill Confidence</h2>
          
          {skillProgress.length > 0 ? (
            <div className="space-y-4">
              {skillProgress.slice(0, 6).map((skill) => {
                const level = getSkillLevel(skill.proficiency)
                return (
                  <div key={skill.skill} className="flex items-center justify-between py-3 border-b border-gray-200 last:border-0">
                    <div className="flex-1">
                      <p className="font-medium text-gray-900 text-sm">{skill.skill}</p>
                      <p className={`text-xs mt-1 ${level.color}`}>{level.label}</p>
                    </div>
                    
                    {/* Segmented confidence */}
                    <div className="flex gap-1">
                      {[1, 2, 3, 4, 5].map((segment) => (
                        <div
                          key={segment}
                          className={`w-2 h-8 rounded-sm ${
                            segment <= Math.ceil(skill.proficiency / 20)
                              ? 'bg-gray-800'
                              : 'bg-gray-200'
                          } transition-colors duration-300`}
                        />
                      ))}
                    </div>
                  </div>
                )
              })}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500 text-sm">
              Complete quizzes to track your skill levels.
            </div>
          )}
        </div>

        {/* Streak & Momentum */}
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-6">Consistency</h2>
          
          <div className="flex items-start gap-4 mb-6">
            <div className="p-3 rounded-lg bg-orange-50">
              <Flame className="w-8 h-8 text-orange-600" />
            </div>
            <div>
              <p className="text-3xl font-bold text-gray-900">{overview.current_streak_days}</p>
              <p className="text-sm text-gray-600">day streak</p>
              {overview.current_streak_days >= 7 && (
                <p className="text-xs text-green-600 mt-1 flex items-center gap-1">
                  <CheckCircle2 className="w-3 h-3" />
                  You're building a habit!
                </p>
              )}
            </div>
          </div>

          {/* Micro action */}
          <div className="p-4 rounded-lg bg-gray-50 border border-gray-200">
            <p className="text-sm font-medium text-gray-900 mb-2">Next Best Action</p>
            <p className="text-sm text-gray-600 mb-3">
              {overview.current_streak_days < 3 
                ? "Watch one video today to keep building your streak."
                : "Take a quiz on your weakest topic to improve retention."}
            </p>
            <button className="text-xs font-medium text-gray-700 hover:text-gray-900 flex items-center gap-1 transition-colors">
              Start now <ChevronRight className="w-3 h-3" />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default AnalyticsPage
