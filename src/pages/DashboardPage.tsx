import { useState } from 'react'
import { TrendingUp, Clock, Flame, Zap, Award, Brain, Rocket, ChevronRight, PlayCircle } from 'lucide-react'
import { useAuthStore } from '../store/authStore'
import RecommendationCarousel from '../components/recommendations/RecommendationCarousel'
import CategoryFilter from '../components/recommendations/CategoryFilter'
import PersonalizedFeed from '../components/recommendations/PersonalizedFeed'

const DashboardPage = () => {
  const { user } = useAuthStore()
  const [category, setCategory] = useState('All')

  const stats = [
    { label: 'Total Watch Time', value: '12h', icon: Clock, color: 'text-cyan-400', bg: 'bg-cyan-500/10', border: 'border-cyan-500/20' },
    { label: 'Avg Quiz Score', value: '78%', icon: Award, color: 'text-violet-400', bg: 'bg-violet-500/10', border: 'border-violet-500/20' },
    { label: 'Learning Streak', value: '7 days', icon: Flame, color: 'text-orange-400', bg: 'bg-orange-500/10', border: 'border-orange-500/20' },
    { label: 'Completion Rate', value: '42%', icon: TrendingUp, color: 'text-emerald-400', bg: 'bg-emerald-500/10', border: 'border-emerald-500/20' },
  ]

  return (
    <div className="space-y-10 animate-fade-in">
      {/* Hero Section */}
      <section className="relative overflow-hidden rounded-3xl border border-white/5 bg-slate-900/40 backdrop-blur-sm shadow-2xl group">
        <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/10 via-purple-500/5 to-transparent opacity-50 group-hover:opacity-100 transition-opacity duration-700" />
        
        {/* Decorative elements */}
        <div className="absolute -top-24 -right-24 w-64 h-64 bg-indigo-500/20 rounded-full blur-3xl animate-pulse-glow" />
        <div className="absolute -bottom-24 -left-24 w-64 h-64 bg-cyan-500/20 rounded-full blur-3xl animate-pulse-glow" style={{ animationDelay: '1.5s' }} />

        <div className="relative z-10 p-8 md:p-12">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/5 border border-white/10 text-xs font-medium text-indigo-300 mb-6 backdrop-blur-md">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-indigo-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-indigo-500"></span>
              </span>
              AI-Powered Learning Engine Active
            </div>

            <h1 className="text-4xl md:text-5xl font-bold text-white mb-4 tracking-tight">
              Welcome back, <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-300 to-indigo-400">{user?.fullName || 'Learner'}</span>
            </h1>
            <p className="text-lg text-slate-400 mb-8 max-w-xl leading-relaxed">
              Your personalized learning path has been updated with new recommendations based on your recent progress.
            </p>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {stats.map((stat, i) => (
                <div 
                  key={stat.label}
                  className={`
                    p-4 rounded-2xl border ${stat.border} ${stat.bg} backdrop-blur-sm
                    hover:scale-105 transition-transform duration-300 cursor-pointer
                  `}
                  style={{ animationDelay: `${i * 100}ms` }}
                >
                  <div className="flex items-center gap-3 mb-2">
                    <stat.icon className={`w-5 h-5 ${stat.color}`} />
                    <span className="text-xs text-slate-400 font-medium uppercase tracking-wider">{stat.label}</span>
                  </div>
                  <div className="text-2xl font-bold text-white">{stat.value}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Quick Actions */}
      <section className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="group relative overflow-hidden rounded-2xl bg-gradient-to-r from-blue-600 to-indigo-600 p-1 shadow-lg hover:shadow-indigo-500/25 transition-all duration-300 hover:-translate-y-1 cursor-pointer">
          <div className="absolute inset-0 bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-20" />
          <div className="relative h-full bg-slate-900/90 rounded-xl p-6 flex flex-col justify-between overflow-hidden">
            <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity transform group-hover:scale-110 duration-500">
              <PlayCircle size={120} />
            </div>
            
            <div>
              <div className="w-12 h-12 rounded-xl bg-blue-500/20 flex items-center justify-center mb-4 text-blue-400 group-hover:text-blue-300 transition-colors">
                <Rocket className="w-6 h-6" />
              </div>
              <h3 className="text-xl font-bold text-white mb-2">Continue Watching</h3>
              <p className="text-slate-400 text-sm">Pick up right where you left off in "Advanced React Patterns"</p>
            </div>
            
            <div className="mt-6 flex items-center text-blue-400 text-sm font-medium group-hover:text-blue-300">
              Resume Session <ChevronRight className="w-4 h-4 ml-1 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>
        </div>

        <div className="group relative overflow-hidden rounded-2xl bg-gradient-to-r from-violet-600 to-fuchsia-600 p-1 shadow-lg hover:shadow-fuchsia-500/25 transition-all duration-300 hover:-translate-y-1 cursor-pointer">
          <div className="absolute inset-0 bg-[url('https://grainy-gradients.vercel.app/noise.svg')] opacity-20" />
          <div className="relative h-full bg-slate-900/90 rounded-xl p-6 flex flex-col justify-between overflow-hidden">
            <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity transform group-hover:scale-110 duration-500">
              <Brain size={120} />
            </div>
            
            <div>
              <div className="w-12 h-12 rounded-xl bg-violet-500/20 flex items-center justify-center mb-4 text-violet-400 group-hover:text-violet-300 transition-colors">
                <Zap className="w-6 h-6" />
              </div>
              <h3 className="text-xl font-bold text-white mb-2">Daily Skill Challenge</h3>
              <p className="text-slate-400 text-sm">Complete today's quiz to keep your streak alive!</p>
            </div>
            
            <div className="mt-6 flex items-center text-violet-400 text-sm font-medium group-hover:text-violet-300">
              Start Quiz <ChevronRight className="w-4 h-4 ml-1 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>
        </div>
      </section>

      {/* Recommendations Section */}
      <section className="space-y-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-white flex items-center gap-2">
              Recommended for You 
              <span className="text-xs px-2 py-1 rounded-md bg-white/10 text-slate-400 font-normal">Based on your goals</span>
            </h2>
          </div>
          <CategoryFilter activeCategory={category} onChange={setCategory} />
        </div>
        
        <PersonalizedFeed>
          {user?.id ? (
            <div className="relative">
              {/* Blur fade on edges */}
              <div className="absolute left-0 top-0 bottom-0 w-8 bg-gradient-to-r from-slate-900 to-transparent z-10 pointer-events-none" />
              <div className="absolute right-0 top-0 bottom-0 w-8 bg-gradient-to-l from-slate-900 to-transparent z-10 pointer-events-none" />
              
              <RecommendationCarousel userId={user.id} />
            </div>
          ) : (
            <div className="card-premium p-10 text-center">
              <div className="w-16 h-16 rounded-full bg-slate-800 flex items-center justify-center mx-auto mb-4">
                <User size={32} className="text-slate-500" />
              </div>
              <h3 className="text-lg font-medium text-white mb-2">Sign in to view recommendations</h3>
              <p className="text-slate-400 mb-6">We curate content based on your learning profile.</p>
              <button className="btn-primary">Sign In</button>
            </div>
          )}
        </PersonalizedFeed>
      </section>
    </div>
  )
}

export default DashboardPage
