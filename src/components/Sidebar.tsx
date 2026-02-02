import { NavLink } from 'react-router-dom'
import { Home, Video, Map, BarChart3, BookOpen } from 'lucide-react'
import { useLearning } from '../contexts/LearningContext'
import ProgressBar from './ProgressBar'

const Sidebar = () => {
  const { analytics, userProfile } = useLearning()

  const navItems = [
    { to: '/dashboard', icon: Home, label: 'Dashboard' },
    { to: '/roadmap', icon: Map, label: 'Roadmap' },
    { to: '/analytics', icon: BarChart3, label: 'Analytics' },
  ]

  const progress = analytics.totalVideos > 0 
    ? (analytics.completedVideos / analytics.totalVideos) * 100 
    : 0

  return (
    <aside className="w-64 bg-white border-r border-gray-200 flex flex-col">
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center gap-2">
          <BookOpen className="w-8 h-8 text-primary-600" />
          <h1 className="text-xl font-bold text-gray-900">Avinya</h1>
        </div>
      </div>

      <nav className="flex-1 p-4 space-y-1">
        {navItems.map(item => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                isActive
                  ? 'bg-primary-50 text-primary-700'
                  : 'text-gray-700 hover:bg-gray-100'
              }`
            }
          >
            <item.icon className="w-5 h-5" />
            <span className="font-medium">{item.label}</span>
          </NavLink>
        ))}
      </nav>

      {userProfile && (
        <div className="p-4 border-t border-gray-200">
          <div className="bg-gradient-to-br from-primary-50 to-primary-100 rounded-lg p-4">
            <h3 className="text-sm font-semibold text-gray-900 mb-2">
              Learning Progress
            </h3>
            <ProgressBar progress={progress} className="mb-2" />
            <p className="text-xs text-gray-600">
              {analytics.completedVideos} of {analytics.totalVideos} videos completed
            </p>
            <div className="mt-3 pt-3 border-t border-primary-200">
              <div className="flex justify-between text-xs">
                <span className="text-gray-600">Streak</span>
                <span className="font-semibold text-primary-700">
                  {analytics.learningStreak} days 🔥
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </aside>
  )
}

export default Sidebar
