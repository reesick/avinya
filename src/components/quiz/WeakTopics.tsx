interface WeakTopicsProps {
  topics: string[]
}

const WeakTopics = ({ topics }: WeakTopicsProps) => {
  if (topics.length === 0) return null

  return (
    <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4">
      <h3 className="font-semibold text-gray-900 mb-2">Weak Topics</h3>
      <div className="flex flex-wrap gap-2">
        {topics.map((topic) => (
          <span
            key={topic}
            className="px-3 py-1 rounded-full bg-yellow-100 text-yellow-800 text-xs font-medium"
          >
            {topic}
          </span>
        ))}
      </div>
    </div>
  )
}

export default WeakTopics
