interface MilestoneListProps {
  milestones: { title: string; status: 'completed' | 'in_progress' | 'upcoming' }[]
}

const MilestoneList = ({ milestones }: MilestoneListProps) => {
  return (
    <ul className="space-y-3">
      {milestones.map((milestone) => (
        <li key={milestone.title} className="flex items-center gap-3">
          <span
            className={`w-3 h-3 rounded-full ${
              milestone.status === 'completed'
                ? 'bg-green-500'
                : milestone.status === 'in_progress'
                ? 'bg-primary-500'
                : 'bg-gray-300'
            }`}
          />
          <p className="text-sm text-gray-700">{milestone.title}</p>
        </li>
      ))}
    </ul>
  )
}

export default MilestoneList
