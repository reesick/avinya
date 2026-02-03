import { CATEGORIES, DIFFICULTY_LEVELS } from '../../utils/constants'

interface MetadataFormProps {
  formState: {
    title: string
    description: string
    category: string
    difficulty: string
    tags: string
  }
  onChange: (value: Partial<MetadataFormProps['formState']>) => void
}

const MetadataForm = ({ formState, onChange }: MetadataFormProps) => {
  return (
    <div className="space-y-4">
      <input
        type="text"
        value={formState.title}
        onChange={(event) => onChange({ title: event.target.value })}
        placeholder="Video title"
        className="w-full px-4 py-3 border border-gray-200 rounded-lg"
      />
      <textarea
        value={formState.description}
        onChange={(event) => onChange({ description: event.target.value })}
        placeholder="Short description"
        rows={4}
        className="w-full px-4 py-3 border border-gray-200 rounded-lg"
      />
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <select
          value={formState.category}
          onChange={(event) => onChange({ category: event.target.value })}
          className="w-full px-4 py-3 border border-gray-200 rounded-lg"
        >
          {CATEGORIES.map((category) => (
            <option key={category} value={category}>
              {category}
            </option>
          ))}
        </select>
        <select
          value={formState.difficulty}
          onChange={(event) => onChange({ difficulty: event.target.value })}
          className="w-full px-4 py-3 border border-gray-200 rounded-lg"
        >
          {DIFFICULTY_LEVELS.map((level) => (
            <option key={level} value={level}>
              {level}
            </option>
          ))}
        </select>
      </div>
      <input
        type="text"
        value={formState.tags}
        onChange={(event) => onChange({ tags: event.target.value })}
        placeholder="Tags (comma separated)"
        className="w-full px-4 py-3 border border-gray-200 rounded-lg"
      />
    </div>
  )
}

export default MetadataForm
