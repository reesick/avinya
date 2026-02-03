interface PersonalizedFeedProps {
  children: React.ReactNode
}

const PersonalizedFeed = ({ children }: PersonalizedFeedProps) => {
  return (
    <section className="space-y-4">
      <div>
        <h2 className="text-xl font-semibold text-gray-900">Personalized Feed</h2>
        <p className="text-sm text-gray-500">Curated based on your progress and interests</p>
      </div>
      {children}
    </section>
  )
}

export default PersonalizedFeed
