import { MessageCircle, Bell } from 'lucide-react'
import { useLearning } from '../contexts/LearningContext'
import Button from './Button'

interface TopbarProps {
  onToggleChatbot: () => void
}

const Topbar = ({ onToggleChatbot }: TopbarProps) => {
  const { userProfile } = useLearning()

  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">
            Welcome back, {userProfile?.name || 'Learner'}!
          </h2>
          <p className="text-sm text-gray-500">
            Continue your learning journey
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button className="p-2 rounded-lg hover:bg-gray-100 transition-colors relative">
            <Bell className="w-5 h-5 text-gray-600" />
            <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
          </button>

          <Button
            variant="secondary"
            onClick={onToggleChatbot}
            className="flex items-center gap-2"
          >
            <MessageCircle className="w-4 h-4" />
            AI Tutor
          </Button>

          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary-400 to-primary-600 flex items-center justify-center text-white font-semibold">
            {userProfile?.name?.[0]?.toUpperCase() || 'L'}
          </div>
        </div>
      </div>
    </header>
  )
}

export default Topbar
