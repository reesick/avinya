import { MessageCircle } from 'lucide-react'
import { useUIStore } from '../../store/uiStore'

const ChatWidget = () => {
  const { openChat } = useUIStore()

  return (
    <button
      onClick={openChat}
      className="fixed right-6 bottom-6 w-12 h-12 rounded-full bg-primary-600 text-white shadow-lg flex items-center justify-center hover:bg-primary-700"
      aria-label="Open chat"
    >
      <MessageCircle className="w-5 h-5" />
    </button>
  )
}

export default ChatWidget
