interface MessageBubbleProps {
  message: string
  sender: 'user' | 'bot'
  timestamp: string
}

const MessageBubble = ({ message, sender, timestamp }: MessageBubbleProps) => {
  return (
    <div className={`flex ${sender === 'user' ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[80%] rounded-xl px-4 py-3 ${
          sender === 'user'
            ? 'bg-primary-600 text-white'
            : 'bg-gray-100 text-gray-900'
        }`}
      >
        <p className="text-sm">{message}</p>
        <p className={`text-xs mt-2 ${sender === 'user' ? 'text-primary-100' : 'text-gray-500'}`}>
          {timestamp}
        </p>
      </div>
    </div>
  )
}

export default MessageBubble
