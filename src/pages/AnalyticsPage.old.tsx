import { useState, useEffect } from 'react'
import { ArrowUpRight, ArrowDownRight, Clock, AlertCircle, CheckCircle2, TrendingUp, Minus, ChevronRight } from 'lucide-react'
import { progressService, ProgressOverview, TopicTime, QuizTrend, RecentActivity, SkillProgress } from '../services/progressService'

const AnalyticsPage = () => {
  const [overview, setOverview] = useState<ProgressOverview | null>(null)
  const [topicTime, setTopicTime] = useState<TopicTime[]>([])
  const [quizTrend, setQuizTrend] = useState<QuizTrend[]>([])
  const [recentActivity, setRecentActivity] = useState<RecentActivity[]>([])
  const [skillProgress, setSkillProgress] = useState<SkillProgress[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadProgressData()
  }, [])

  const loadProgressData = async () => {
    try {
      setLoading(true)
      const [overviewData, topicData, quizData, activityData, skillData] = await Promise.all([
        progressService.getProgressOverview(),
        progressService.getTimeByTopic(),
        progressService.getQuizTrend(10),
        progressService.getRecentActivity(10),
        progressService.getSkillProgress(),
      ])
      
      setOverview(overviewData)
      setTopicTime(topicData)
      setQuizTrend(quizData)
      setRecentActivity(activityData)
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
          <div className="w-12 h-12 border-3 border-slate-700 border-t-slate-400 rounded-full animate-spin mx-auto mb-3"></div>
          <p className="text-sm text-slate-500">Loading your progress...</p>
        </div>
      </div>
    )
  }

  if (!overview) {
    return (
      <div className="text-center text-gray-400 py-24">
        <div className="relative inline-block mb-6">
          <Activity className="w-20 h-20 text-slate-600" />
          <div className="absolute inset-0 bg-blue-500/20 blur-xl rounded-full" />
        </div>
        <h3 className="text-xl font-medium text-white mb-2">No Data Available</h3>
        <p className="max-w-md mx-auto">Complete your first lesson to unlock analytics insights and track your progress!</p>
      </div>
    )
  }

  const maxHours = Math.max(...topicTime.map(t => t.hours), 1)
  const maxScore = 100

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="relative overflow-hidden rounded-3xl border border-white/5 bg-slate-900/60 backdrop-blur-xl p-8 group">
        <div className="absolute inset-0 bg-gradient-to-r from-cyan-500/5 to-blue-500/5 opacity-50 group-hover:opacity-100 transition-opacity duration-700" />
        
        {/* Glow Effects */}
        <div className="absolute -top-24 -right-24 w-64 h-64 bg-cyan-500/20 rounded-full blur-3xl animate-pulse-glow" />
        <div className="absolute -bottom-24 -left-24 w-64 h-64 bg-blue-500/20 rounded-full blur-3xl animate-pulse-glow" style={{ animationDelay: '1s' }} />

        <div className="relative z-10 flex items-center gap-6">
          <div className="relative">
            <div className="absolute inset-0 bg-cyan-500 blur-xl opacity-20" />
            <div className="relative w-16 h-16 rounded-2xl bg-gradient-to-br from-slate-800 to-slate-900 border border-white/10 flex items-center justify-center shadow-2xl">
              <TrendingUp size={32} className="text-cyan-400" />
            </div>
          </div>
          <div>
            <h1 className="text-3xl font-bold text-white mb-2 tracking-tight">Learning Analytics</h1>
            <p className="text-slate-400 flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              Real-time performance tracking
            </p>
          </div>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { icon: Clock, label: 'Total Watch Time', value: `${overview.total_watch_time_hours}h`, sub: null, color: 'text-cyan-400', gradient: 'from-cyan-500/20 to-blue-500/20' },
          { icon: Target, label: 'Avg Quiz Score', value: `${overview.average_quiz_score}%`, sub: null, color: 'text-emerald-400', gradient: 'from-emerald-500/20 to-green-500/20' },
          { icon: Flame, label: 'Learning Streak', value: `${overview.current_streak_days} days`, sub: null, color: 'text-orange-400', gradient: 'from-orange-500/20 to-red-500/20' },
          { icon: CheckCircle2, label: 'Completion Rate', value: `${overview.completion_percentage}%`, sub: `${overview.completed_videos}/${overview.total_videos} videos`, color: 'text-violet-400', gradient: 'from-violet-500/20 to-purple-500/20' }
        ].map((stat, i) => (
          <div key={stat.label} className="group relative overflow-hidden rounded-2xl border border-white/5 bg-slate-800/40 backdrop-blur-sm p-6 hover:-translate-y-1 transition-all duration-300">
            <div className={`absolute inset-0 bg-gradient-to-br ${stat.gradient} opacity-0 group-hover:opacity-100 transition-opacity duration-500`} />
            <div className="relative flex flex-col h-full justify-between">
              <div className="flex items-center justify-between mb-4">
                <div className={`p-3 rounded-xl bg-white/5 border border-white/5 ${stat.color} ring-1 ring-white/5`}>
                  <stat.icon size={24} />
                </div>
                {i === 2 && <Zap size={16} className="text-orange-400 animate-bounce" />}
              </div>
              <div>
                <p className="text-sm text-slate-400 font-medium mb-1">{stat.label}</p>
                <div className="text-3xl font-bold text-white tracking-tight">{stat.value}</div>
                {stat.sub && <p className="text-xs text-slate-500 mt-1 font-medium">{stat.sub}</p>}
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Time Spent Per Topic */}
        <div className="col-span-1 lg:col-span-2 card-premium p-6 md:p-8">
          <div className="flex items-center gap-3 mb-8">
            <div className="p-2 rounded-lg bg-cyan-500/10 text-cyan-400">
              <BarChart3 className="w-6 h-6" />
            </div>
            <h2 className="text-xl font-bold text-white">Focus Areas</h2>
          </div>
          
          {topicTime.length > 0 ? (
            <div className="space-y-6">
              {topicTime.map((item, index) => (
                <div key={item.topic} className="group">
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-medium text-slate-200 group-hover:text-white transition-colors">{item.topic}</span>
                    <div className="text-right">
                      <span className="text-sm font-bold text-white">{item.hours}h</span>
                      <span className="text-xs text-slate-500 ml-2">({item.percentage}%)</span>
                    </div>
                  </div>
                  <div className="w-full bg-slate-700/30 rounded-full h-2.5 overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-1000 ease-out relative overflow-hidden"
                      style={{ 
                        width: `${(item.hours / maxHours) * 100}%`,
                        backgroundColor: index === 0 ? '#06b6d4' : index === 1 ? '#8b5cf6' : '#64748b'
                      }}
                    >
                      <div className="absolute inset-0 bg-white/20 animate-[shimmer_2s_infinite]" />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-12 text-slate-500">
              <Clock className="w-12 h-12 mb-3 opacity-20" />
              <p>No study patterns detected yet</p>
            </div>
          )}
        </div>

        {/* Skills Progress */}
        <div className="card-premium p-6 md:p-8">
          <div className="flex items-center gap-3 mb-8">
            <div className="p-2 rounded-lg bg-violet-500/10 text-violet-400">
              <Award className="w-6 h-6" />
            </div>
            <h2 className="text-xl font-bold text-white">Skill Mastery</h2>
          </div>

          {skillProgress.length > 0 ? (
            <div className="space-y-5 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
              {skillProgress.map((skill, index) => (
                <div key={index} className="bg-slate-800/30 rounded-xl p-4 border border-white/5">
                  <div className="flex items-center justify-between mb-3">
                    <span className="font-semibold text-slate-200 text-sm">{skill.skill}</span>
                    <span className={`text-xs font-bold px-2 py-0.5 rounded ${
                      skill.proficiency > 75 ? 'bg-emerald-500/20 text-emerald-400' : 'bg-blue-500/20 text-blue-400'
                    }`}>
                      {skill.proficiency}%
                    </span>
                  </div>
                  <div className="w-full bg-slate-900 rounded-full h-1.5">
                    <div
                      className="bg-gradient-to-r from-violet-500 to-fuchsia-500 h-1.5 rounded-full transition-all duration-1000"
                      style={{ width: `${skill.proficiency}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-12 text-slate-500">
              <Trophy className="w-12 h-12 mb-3 opacity-20" />
              <p>Complete quizzes to unlock skills</p>
            </div>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
         {/* Quiz Trend */}
         <div className="card-premium p-6 md:p-8">
          <div className="flex items-center gap-3 mb-8">
            <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400">
              <TrendingUp className="w-6 h-6" />
            </div>
            <h2 className="text-xl font-bold text-white">Performance Trend</h2>
          </div>

          {quizTrend.length > 0 ? (
            <div className="h-64 flex items-end justify-between gap-2 px-2">
              {quizTrend.map((item, index) => {
                const height = (item.score / maxScore) * 100
                return (
                  <div key={index} className="flex-1 flex flex-col items-center group relative">
                    {/* Tooltip */}
                    <div className="absolute -top-12 opacity-0 group-hover:opacity-100 transition-all duration-300 z-50 pointer-events-none">
                      <div className="bg-slate-900 border border-slate-700 text-xs rounded-lg p-2 shadow-xl whitespace-nowrap">
                        <div className="font-bold text-white">{item.score}%</div>
                        <div className="text-slate-400">{item.topic}</div>
                      </div>
                    </div>

                    <div className="w-full h-48 flex items-end justify-center">
                      <div
                        className={`w-full max-w-[40px] rounded-t-lg transition-all duration-500 cursor-pointer relative overflow-hidden ${
                          item.score >= 80 ? 'bg-emerald-500' : item.score >= 50 ? 'bg-blue-500' : 'bg-rose-500'
                        } opacity-80 group-hover:opacity-100`}
                        style={{ height: `${height}%` }}
                      >
                         <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent" />
                      </div>
                    </div>
                    <span className="text-[10px] text-slate-500 mt-2 font-medium">
                      {item.date.split('-').slice(1).join('/')}
                    </span>
                  </div>
                )
              })}
            </div>
          ) : (
            <div className="text-center py-12 text-slate-500">
              <Activity className="w-12 h-12 mb-3 opacity-20 mx-auto" />
              <p>No quiz data recorded</p>
            </div>
          )}
        </div>

        {/* Recent Activity */}
        <div className="card-premium p-6 md:p-8">
          <div className="flex items-center gap-3 mb-8">
            <div className="p-2 rounded-lg bg-blue-500/10 text-blue-400">
              <Activity className="w-6 h-6" />
            </div>
            <h2 className="text-xl font-bold text-white">Recent Activity</h2>
          </div>

          {recentActivity.length > 0 ? (
            <div className="space-y-4">
              {recentActivity.map((activity, index) => (
                <div key={index} className="group flex items-center justify-between p-4 rounded-xl bg-white/5 hover:bg-white/10 border border-transparent hover:border-white/5 transition-all duration-300">
                  <div className="flex items-center gap-4">
                    {activity.type === 'video_watch' ? (
                      <div className="w-10 h-10 rounded-full bg-blue-500/20 text-blue-400 flex items-center justify-center shrink-0">
                        <BookOpen size={18} />
                      </div>
                    ) : (
                      <div className="w-10 h-10 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center shrink-0">
                        <Trophy size={18} />
                      </div>
                    )}
                    <div>
                      <p className="text-white font-medium text-sm line-clamp-1 group-hover:text-blue-300 transition-colors">
                        {activity.title}
                      </p>
                      <p className="text-slate-400 text-xs mt-0.5 flex items-center gap-2">
                        <span>{activity.category}</span>
                        <span className="w-1 h-1 bg-slate-600 rounded-full" />
                        <span className={activity.type === 'quiz_result' && Number(activity.score) > 80 ? 'text-emerald-400' : ''}>
                          {activity.type === 'video_watch' 
                            ? `${activity.completion}%`
                            : `Score: ${activity.score}%`
                          }
                        </span>
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12 text-slate-500">
              <p>Start your journey to see history here</p>
            </div>
          )}
        </div>
      </div>

      {/* Insights */}
      <div className="relative overflow-hidden rounded-2xl border border-purple-500/30 bg-gradient-to-br from-purple-900/20 to-indigo-900/20 p-8">
        <div className="absolute top-0 right-0 p-12 bg-purple-500/20 blur-3xl rounded-full" />
        
        <div className="relative z-10">
          <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-3">
            <div className="p-2 rounded-lg bg-yellow-500/20 text-yellow-400">
              <Zap className="w-5 h-5" />
            </div>
            AI Insights
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {overview.current_streak_days > 0 && (
              <div className="flex items-start gap-4 p-4 rounded-xl bg-purple-500/10 border border-purple-500/20">
                <Flame className="w-6 h-6 text-orange-400 shrink-0" />
                <div>
                  <h4 className="font-bold text-white text-sm">On Fire!</h4>
                  <p className="text-sm text-purple-200 mt-1">
                    You're on a <strong>{overview.current_streak_days}-day streak</strong>. 
                    {overview.current_streak_days < 7 ? " Reach 7 days to unlock a badge!" : " Keep it up!"}
                  </p>
                </div>
              </div>
            )}
            
            {overview.average_quiz_score >= 80 && (
               <div className="flex items-start gap-4 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
                <Award className="w-6 h-6 text-emerald-400 shrink-0" />
                <div>
                  <h4 className="font-bold text-white text-sm">Top Performer</h4>
                  <p className="text-sm text-emerald-200 mt-1">
                    Your <strong>{overview.average_quiz_score}% average</strong> puts you in the top 10% of learners.
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default AnalyticsPage
