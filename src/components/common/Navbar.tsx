import { Bell, Search, Menu, Command } from 'lucide-react'
import { useUIStore } from '../../store/uiStore'
import { useAuthStore } from '../../store/authStore'

const Navbar = () => {
  const { toggleSidebar } = useUIStore()
  const { user } = useAuthStore()

  return (
    <header className="sticky top-0 z-30 px-6 py-4 transition-all duration-300">
      <div className="absolute inset-0 bg-white/90 backdrop-blur-xl border-b border-gray-200" />
      
      <div className="relative flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button
            onClick={toggleSidebar}
            className="p-2 rounded-xl text-gray-600 hover:text-gray-900 hover:bg-gray-100 transition-all duration-300 md:hidden"
            aria-label="Toggle sidebar"
          >
            <Menu className="w-6 h-6" />
          </button>

          <div className="relative hidden md:block group">
            <div className="absolute inset-0 bg-gradient-to-r from-blue-500/10 to-purple-500/10 rounded-xl blur opacity-0 group-focus-within:opacity-100 transition-opacity duration-500" />
            <div className="relative flex items-center">
              <Search className="w-4 h-4 text-gray-400 absolute left-4 group-focus-within:text-blue-500 transition-colors" />
              <input
                type="text"
                placeholder="Search..."
                className="pl-11 pr-12 py-2.5 w-64 lg:w-96 bg-white border border-gray-200 rounded-xl text-gray-900 placeholder-gray-500 focus:outline-none focus:bg-white focus:border-blue-500 transition-all duration-300 text-sm"
              />
              <div className="absolute right-3 flex items-center gap-1.5 pointer-events-none">
                <div className="hidden lg:flex items-center gap-1 px-1.5 py-0.5 rounded border border-gray-200 bg-gray-50 text-[10px] font-medium text-gray-400">
                  <Command className="w-3 h-3" />
                  <span>K</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-3 sm:gap-5">
          <button className="relative p-2.5 rounded-xl text-gray-600 hover:text-gray-900 hover:bg-gray-100 transition-all duration-300 group">
            <Bell className="w-5 h-5 group-hover:animate-swing" />
            <span className="absolute top-2.5 right-2.5 w-2 h-2 bg-red-500 rounded-full border-2 border-white animate-ping" />
            <span className="absolute top-2.5 right-2.5 w-2 h-2 bg-red-500 rounded-full border-2 border-white" />
          </button>
          
          <div className="h-8 w-px bg-gray-200 hidden sm:block" />

          <div className="flex items-center gap-3 pl-2 py-1 pr-1 rounded-full hover:bg-gray-100 transition-colors cursor-pointer group">
            <div className="hidden sm:block text-right">
              <p className="text-sm font-medium text-gray-900 group-hover:text-gray-900 transition-colors">{user?.fullName || 'Learner'}</p>
              <p className="text-xs text-gray-500 group-hover:text-blue-600 transition-colors">Free Plan</p>
            </div>
            <div className="relative">
              <div className="absolute inset-0 bg-gradient-to-tr from-blue-500 to-purple-500 rounded-full blur opacity-0 group-hover:opacity-75 transition-opacity duration-300" />
              <div className="relative w-10 h-10 rounded-full bg-gray-100 border-2 border-white flex items-center justify-center text-gray-700 font-semibold bg-gradient-to-br from-gray-100 to-gray-200 group-hover:from-blue-500 group-hover:to-purple-500 group-hover:text-white transition-all duration-300">
                {user?.fullName?.[0] || 'U'}
              </div>
              <div className="absolute bottom-0 right-0 w-3 h-3 bg-emerald-500 border-2 border-white rounded-full"></div>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}

export default Navbar
