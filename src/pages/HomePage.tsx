import { Link } from 'react-router-dom'
import { Play, Star, Zap, TrendingUp, ArrowRight, Sparkles, Code2, Lightbulb } from 'lucide-react'
import VideoGrid from '../components/video/VideoGrid'
import { mockVideos } from '../data/mockVideos'

const HomePage = () => {
  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-900 via-slate-800 to-slate-900 text-white overflow-hidden relative">
      {/* Advanced animated background with multiple layers */}
      <div className="fixed inset-0 opacity-40 pointer-events-none">
        <div className="absolute top-0 left-1/4 w-96 h-96 bg-blue-500 rounded-full mix-blend-multiply filter blur-3xl animate-blob opacity-30"></div>
        <div className="absolute top-1/3 right-1/4 w-96 h-96 bg-purple-500 rounded-full mix-blend-multiply filter blur-3xl animate-blob-reverse opacity-30" style={{ animationDelay: '2s' }}></div>
        <div className="absolute bottom-0 left-1/2 w-96 h-96 bg-pink-500 rounded-full mix-blend-multiply filter blur-3xl animate-blob opacity-20" style={{ animationDelay: '4s' }}></div>
        <div className="absolute top-1/2 right-0 w-80 h-80 bg-cyan-500 rounded-full mix-blend-screen filter blur-3xl opacity-20" style={{ animationDelay: '3s' }}></div>
      </div>

      {/* Animated grid background */}
      <div className="fixed inset-0 opacity-5 pointer-events-none">
        <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
              <path d="M 40 0 L 0 0 0 40" fill="none" stroke="white" strokeWidth="0.5"/>
            </pattern>
          </defs>
          <rect width="100%" height="100%" fill="url(#grid)" />
        </svg>
      </div>

      {/* Hero Section */}
      <section className="relative z-10 min-h-screen flex items-center justify-center px-6">
        <div className="max-w-5xl mx-auto text-center space-y-8 py-20">
          {/* Premium Badge with animation */}
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-gradient-to-r from-blue-600/30 to-purple-600/30 border border-blue-400/50 backdrop-blur-md shadow-lg shadow-blue-500/20 animate-fade-in-up">
            <Sparkles size={16} className="text-yellow-300 animate-pulse" />
            <span className="text-sm font-semibold bg-gradient-to-r from-blue-300 to-purple-300 bg-clip-text text-transparent">Next-Generation Learning</span>
            <Zap size={16} className="text-yellow-300 animate-pulse" />
          </div>

          {/* Main heading with enhanced gradient */}
          <div className="space-y-4">
            <h1 className="text-6xl md:text-8xl font-black bg-gradient-to-r from-blue-300 via-purple-300 to-pink-300 bg-clip-text text-transparent animate-fade-in-up" style={{ animationDelay: '0.2s' }}>
              EduTube
            </h1>
            <div className="h-1 w-40 mx-auto bg-gradient-to-r from-cyan-400 via-blue-400 to-purple-400 rounded-full opacity-60 blur-sm animate-pulse"></div>
            <h2 className="text-2xl md:text-4xl font-bold text-gray-100 leading-tight" style={{ animationDelay: '0.4s' }}>
              <span className="bg-gradient-to-r from-cyan-300 to-blue-400 bg-clip-text text-transparent">Master Any Skill,</span>
              <br />
              <span className="text-gray-300">Personalized Just for You</span>
            </h2>
          </div>

          {/* Enhanced Description */}
          <p className="text-lg text-gray-300 max-w-2xl mx-auto leading-relaxed opacity-90 animate-fade-in-up" style={{ animationDelay: '0.6s' }}>
            Experience the future of education with <span className="text-transparent bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text font-semibold">AI-powered recommendations</span>, interactive quizzes, and personalized learning paths designed to unlock your potential.
          </p>

          {/* Advanced Features Grid */}
          <div className="grid grid-cols-3 gap-4 my-12 animate-fade-in-up" style={{ animationDelay: '0.8s' }}>
            {[
              { icon: Play, label: '10K+ Videos', color: 'from-blue-500 to-cyan-500' },
              { icon: Star, label: 'Expert Curated', color: 'from-purple-500 to-pink-500' },
              { icon: TrendingUp, label: 'Real Progress', color: 'from-orange-500 to-red-500' },
            ].map((feature, i) => (
              <div
                key={i}
                className="group p-4 rounded-2xl bg-gradient-to-br from-slate-800/50 to-slate-700/30 border border-slate-600/30 hover:border-slate-600/80 backdrop-blur-lg transition-all duration-300 hover:shadow-2xl hover:shadow-slate-700/50 hover:scale-105"
              >
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${feature.color} opacity-80 mx-auto mb-2 flex items-center justify-center group-hover:scale-110 transition-transform`}>
                  <feature.icon size={20} className="text-white" />
                </div>
                <p className="font-semibold text-sm text-gray-100 group-hover:text-white transition-colors">{feature.label}</p>
              </div>
            ))}
          </div>

          {/* CTA Buttons with enhanced effects */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center pt-4 animate-fade-in-up" style={{ animationDelay: '1s' }}>
            <Link
              to="/signup"
              className="group relative px-10 py-4 rounded-xl font-bold text-lg transition-all duration-300 overflow-hidden"
            >
              <div className="absolute inset-0 bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 opacity-100 group-hover:opacity-110 blur group-hover:blur-lg transition-all"></div>
              <div className="absolute inset-0 bg-gradient-to-r from-blue-500 to-purple-600"></div>
              <div className="relative flex items-center justify-center gap-2 group-hover:gap-3 transition-all">
                Start Learning
                <ArrowRight size={20} className="group-hover:translate-x-1 transition-transform" />
              </div>
            </Link>
            <Link
              to="/login"
              className="px-10 py-4 rounded-xl border-2 border-gray-400 hover:border-gray-300 font-bold text-lg transition-all duration-300 hover:bg-gradient-to-r hover:from-gray-500/10 hover:to-gray-500/5 backdrop-blur hover:backdrop-blur-md"
            >
              Sign In
            </Link>
          </div>

          {/* Stats section */}
          <div className="flex justify-center gap-12 pt-12 text-sm text-gray-400 animate-fade-in-up" style={{ animationDelay: '1.2s' }}>
            <div className="text-center">
              <div className="text-2xl font-bold text-cyan-300">50K+</div>
              <div>Active Learners</div>
            </div>
            <div className="h-12 w-px bg-gradient-to-b from-transparent via-slate-600 to-transparent"></div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-300">4.9/5</div>
              <div>Average Rating</div>
            </div>
            <div className="h-12 w-px bg-gradient-to-b from-transparent via-slate-600 to-transparent"></div>
            <div className="text-center">
              <div className="text-2xl font-bold text-pink-300">98%</div>
              <div>Completion Rate</div>
            </div>
          </div>
        </div>
      </section>

      {/* Trending Videos Section */}
      <section className="relative z-10 max-w-7xl mx-auto px-6 py-24 space-y-16">
        <div className="space-y-4 text-center animate-fade-in-up">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-gradient-to-r from-cyan-600/30 to-blue-600/30 border border-cyan-400/50 backdrop-blur-md">
            <Code2 size={16} className="text-cyan-300" />
            <span className="text-sm font-semibold text-cyan-300">Trending Courses</span>
          </div>
          <h3 className="text-5xl font-bold text-white">What's Popular Right Now</h3>
          <p className="text-gray-400 text-lg">Dive into the most sought-after courses and trending topics</p>
        </div>

        <div className="relative">
          {/* Glow background */}
          <div className="absolute -top-12 left-1/2 -translate-x-1/2 w-96 h-40 bg-gradient-to-b from-purple-500/30 to-transparent blur-3xl"></div>
          
          <div className="relative bg-gradient-to-br from-slate-800/50 via-slate-800/30 to-slate-700/20 rounded-3xl p-12 border border-slate-600/30 backdrop-blur-xl shadow-2xl shadow-slate-900/50">
            <VideoGrid
              videos={mockVideos.slice(0, 6).map((video) => ({
                video_id: video.id,
                title: video.title,
                category: video.topic,
                duration: video.duration,
                thumbnail_url: video.thumbnailUrl,
              }))}
            />
          </div>
        </div>

        {/* Bottom CTA */}
        <div className="text-center pt-12 animate-fade-in-up">
          <Link
            to="/login"
            className="inline-flex items-center gap-3 px-8 py-4 rounded-xl border-2 border-transparent bg-gradient-to-r from-blue-500/20 to-purple-500/20 hover:from-blue-500/40 hover:to-purple-500/40 transition-all duration-300 font-semibold text-transparent bg-clip-text gradient-text hover:scale-105"
          >
            <Lightbulb size={20} />
            Explore All Courses
            <ArrowRight size={20} />
          </Link>
        </div>
      </section>

      <style>{`
        @keyframes gradient-shift {
          0%, 100% {
            background-position: 0% 50%;
          }
          50% {
            background-position: 100% 50%;
          }
        }
      `}</style>
    </div>
  )
}

export default HomePage
