interface PillSelectorProps {
  options: string[]
  selected: string
  onChange: (value: string) => void
  className?: string
}

const PillSelector = ({ options, selected, onChange, className = '' }: PillSelectorProps) => {
  return (
    <div className={`inline-flex bg-gray-100 rounded-lg p-1 ${className}`}>
      {options.map(option => (
        <button
          key={option}
          type="button"
          onClick={() => onChange(option)}
          className={`px-4 py-2 rounded-md text-sm font-medium transition-all ${
            selected === option
              ? 'bg-white text-gray-900 shadow-sm'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          {option}
        </button>
      ))}
    </div>
  )
}

export default PillSelector
