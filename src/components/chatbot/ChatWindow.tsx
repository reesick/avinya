import { useState } from 'react'
import { X, Send, Bot } from 'lucide-react'
import MessageBubble from './MessageBubble'
import { useUIStore } from '../../store/uiStore'

type Message = {
  id: string
  sender: 'user' | 'bot'
  message: string
  timestamp: string
}

const ChatWindow = () => {
  const { isChatOpen, closeChat } = useUIStore()
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      sender: 'bot',
      message: "Hi! I'm your EduTube assistant. Ask me about your roadmap or weak topics.",
      timestamp: 'Just now',
    },
  ])
  const [input, setInput] = useState('')
  const [isSending, setIsSending] = useState(false)

  if (!isChatOpen) return null

  const handleSend = async () => {
    if (!input.trim()) return
    if (isSending) return

    const newMessage: Message = {
      id: `${Date.now()}`,
      sender: 'user',
      message: input,
      timestamp: 'Now',
    }

    setMessages((prev) => [...prev, newMessage])
    setInput('')

    setIsSending(true)
    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify({ message: newMessage.message }),
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData?.detail || 'Failed to get a response')
      }

      const data = await response.json()
      const botMessage: Message = {
        id: `${Date.now()}-bot`,
        sender: 'bot',
        message: data.reply || 'I am here to help. What should we explore next?',
        timestamp: 'Now',
      }
      setMessages((prev) => [...prev, botMessage])
    } catch (err: any) {
      const botMessage: Message = {
        id: `${Date.now()}-bot-error`,
        sender: 'bot',
        message: err?.message || 'Sorry, I could not respond right now.',
        timestamp: 'Now',
      }
      setMessages((prev) => [...prev, botMessage])
    } finally {
      setIsSending(false)
    }
  }

  return (
    <div className="fixed right-6 bottom-6 w-80 bg-gradient-to-br from-slate-800 to-slate-700 shadow-xl rounded-2xl border border-slate-600/20 z-50">
      <div className="flex items-center justify-between px-4 py-3 border-b border-slate-600/20">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-400 to-purple-500 flex items-center justify-center">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <h3 className="font-semibold text-white">AI Tutor</h3>
        </div>
        <button onClick={closeChat} className="p-1 rounded hover:bg-slate-700/50 text-gray-400">
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="p-4 space-y-3 max-h-72 overflow-y-auto scrollbar-thin">
        {messages.map((message) => (
          <MessageBubble
            key={message.id}
            message={message.message}
            sender={message.sender}
            timestamp={message.timestamp}
          />
        ))}
      </div>

      <div className="px-4 py-3 border-t border-slate-600/20 flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSend()}
          placeholder="Ask something..."
          className="flex-1 px-3 py-2 bg-slate-700/50 border border-slate-600/30 rounded-lg text-sm text-white placeholder-gray-500 focus:outline-none focus:border-blue-500/50 focus:bg-slate-700/70"
        />
        <button
          onClick={handleSend}
          disabled={isSending}
          className="px-3 py-2 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-lg hover:shadow-lg hover:shadow-purple-500/50 transition-all disabled:opacity-60"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  )
}

export default ChatWindow
