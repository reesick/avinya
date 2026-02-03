import RoadmapCard from '../components/roadmap/RoadmapCard'
import MilestoneList from '../components/roadmap/MilestoneList'
import { Map, Compass, Flag, Sparkles } from 'lucide-react'
import { mockRoadmap } from '../data/mockRoadmap'

const RoadmapPage = () => {
  const milestones: { title: string; status: 'completed' | 'in_progress' | 'upcoming' }[] = mockRoadmap.map((step) => ({
    title: step.title,
    status: step.isCompleted ? 'completed' : step.isActive ? 'in_progress' : 'upcoming',
  }))

  return (
    <div className="space-y-8">
      <section className="card-premium p-6 md:p-8 relative overflow-hidden">
        <div className="absolute -top-10 -right-10 w-48 h-48 bg-purple-500/30 rounded-full blur-3xl animate-blob" />
        <div className="absolute -bottom-10 -left-10 w-48 h-48 bg-cyan-500/30 rounded-full blur-3xl animate-blob-reverse" />
        <div className="relative flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-cyan-500 to-purple-600 flex items-center justify-center">
            <Map size={22} className="text-white" />
          </div>
          <div>
            <p className="text-sm text-gray-300">Your Journey</p>
            <h1 className="text-2xl md:text-3xl font-bold text-white">Learning Roadmaps</h1>
          </div>
        </div>
        <p className="text-sm text-gray-400 mt-3">Choose a path and track your progress with milestones and achievements.</p>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card-hover p-1">
          <RoadmapCard
            title="Python Basics"
            description="Master Python fundamentals with structured lessons."
            progress={40}
            totalVideos={15}
            estimatedHours={10}
          />
        </div>
        <div className="card-hover p-1">
          <RoadmapCard
            title="Frontend Foundations"
            description="Build solid React and TypeScript skills."
            progress={15}
            totalVideos={12}
            estimatedHours={8}
          />
        </div>
      </section>

      <section className="card-premium p-6">
        <div className="flex items-center gap-2 mb-4">
          <Compass size={18} className="text-cyan-300" />
          <h2 className="text-lg font-semibold text-white">Current Roadmap</h2>
          <span className="ml-auto inline-flex items-center gap-1 text-xs text-purple-300">
            <Sparkles size={14} />
            Smart Progress
          </span>
        </div>
        <MilestoneList milestones={milestones} />
        <div className="mt-6 flex items-center gap-2 text-sm text-gray-400">
          <Flag size={16} className="text-yellow-300" />
          Complete milestones to unlock new recommendations.
        </div>
      </section>
    </div>
  )
}

export default RoadmapPage
