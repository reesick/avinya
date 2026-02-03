import { NavLink } from 'react-router-dom'
import { Home, Video, BarChart3, Upload, User, MessageCircle, LogOut, Hexagon } from 'lucide-react'
import { useUIStore } from '../../store/uiStore'
import { useAuthStore } from '../../store/authStore'

const Sidebar = () => {
  const { isSidebarOpen, openChat } = useUIStore()
  const { logout } = useAuthStore()

  return (
    <aside 
      className={`
        relative z-50 flex flex-col bg-white/90 backdrop-blur-xl border-r border-gray-200 
        transition-all duration-500 ease-in-out
        ${isSidebarOpen ? 'w-72' : 'w-20'}
      `}
    >
      <div className="flex items-center gap-3 p-6 mb-6">
        <div className="relative group p-2">
          <div className="absolute inset-0 bg-blue-500 rounded-lg blur opacity-40 group-hover:opacity-60 transition-opacity" />
          <Hexagon className="relative w-8 h-8 text-blue-600 rotate-90" />
        </div>
        <h1 
          className={`
            font-bold text-2xl tracking-tight bg-gradient-to-r from-gray-900 to-gray-600 bg-clip-text text-transparent
            transition-all duration-300
            ${isSidebarOpen ? 'opacity-100 translate-x-0' : 'opacity-0 -translate-x-4 absolute'}
          `}
        >
          EduTube
        </h1>
      </div>

      <nav className="flex-1 px-3 space-y-2">
        {[
          { to: '/dashboard', label: 'Dashboard', icon: Home, color: 'text-cyan-600', glow: 'shadow-cyan-500/20' },
          { to: '/watch/3d02dc56-0f53-4edf-bee3-20b7ff55a282', label: 'Watch', icon: Video, color: 'text-violet-600', glow: 'shadow-violet-500/20' },
          { to: '/analytics', label: 'Analytics', icon: BarChart3, color: 'text-emerald-600', glow: 'shadow-emerald-500/20' },
          { to: '/upload', label: 'Upload', icon: Upload, color: 'text-pink-600', glow: 'shadow-pink-500/20' },
          { to: '/profile', label: 'Profile', icon: User, color: 'text-amber-600', glow: 'shadow-amber-500/20' },
        ].map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `group relative flex items-center gap-4 px-4 py-3.5 rounded-xl transition-all duration-300 ${
                isActive
                  ? 'bg-gradient-to-r from-blue-50 to-transparent text-gray-900 shadow-lg border border-blue-200'
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
              }`
            }
          >
            {({ isActive }) => (
              <>
                <div className={`relative flex items-center justify-center transition-transform duration-300 group-hover:scale-110`}>
                  <div className={`
                    absolute inset-0 rounded-full blur-md opacity-0 group-hover:opacity-100 transition-opacity duration-300
                    ${item.glow} bg-current
                  `} />
                  <item.icon className={`w-5 h-5 relative z-10 ${isActive ? item.color : 'text-current'}`} />
                </div>
                
                <span className={`
                  font-medium whitespace-nowrap transition-all duration-500
                  ${isSidebarOpen ? 'opacity-100 translate-x-0' : 'opacity-0 -translate-x-4 absolute'}
                `}>
                  {item.label}
                </span>

                {isActive && (
                  <div className="absolute left-0 w-1 h-8 bg-gradient-to-b from-blue-500 to-purple-600 rounded-r-full" />
                )}
              </>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 space-y-4">
        {/* Chatbot Button */}
        <button
          onClick={openChat}
          className={`
            group relative w-full flex items-center gap-3 px-4 py-3.5 rounded-xl 
            bg-gradient-to-r from-blue-600 to-violet-600 text-white 
            shadow-[0_8px_20px_-8px_rgba(79,70,229,0.5)] 
            hover:shadow-[0_12px_24px_-8px_rgba(79,70,229,0.6)]
            hover:-translate-y-0.5 transition-all duration-300
            overflow-hidden
          `}
        >
          {/* Animated Sheen */}
          <div className="absolute inset-0 -translate-x-full group-hover:animate-[shimmer_1.5s_infinite] bg-gradient-to-r from-transparent via-white/20 to-transparent z-10" />
          
          <MessageCircle className="w-5 h-5 relative z-20" />
          <span className={`
            font-medium relative z-20 whitespace-nowrap transition-all duration-300
            ${isSidebarOpen ? 'opacity-100 w-auto' : 'opacity-0 w-0 overflow-hidden'}
          `}>
            AI Assistant
          </span>
        </button>

        {/* Logout Button */}
        <button
          className={`
            w-full flex items-center gap-3 px-4 py-3 rounded-xl
            text-gray-600 hover:text-red-600 hover:bg-red-50 
            transition-all duration-200 group
          `}
          onClick={logout}
        >
          <LogOut className="w-5 h-5 group-hover:-translate-x-1 transition-transform" />
          <span className={`
            font-medium whitespace-nowrap transition-all duration-300
            ${isSidebarOpen ? 'opacity-100 w-auto' : 'opacity-0 w-0 overflow-hidden'}
          `}>
            Sign Out
          </span>
        </button>
      </div>
    </aside>
  )
}

export default Sidebar
