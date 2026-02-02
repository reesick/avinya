interface ChipToggleProps {
  label: string
  selected: boolean
  onClick: () => void
  className?: string
}

const ChipToggle = ({ label, selected, onClick, className = '' }: ChipToggleProps) => {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`px-4 py-2 rounded-full text-sm font-medium transition-all ${
        selected
          ? 'bg-primary-600 text-white shadow-md scale-105'
          : 'bg-white text-gray-700 border border-gray-300 hover:border-primary-300 hover:bg-primary-50'
      } ${className}`}
    >
      {label}
    </button>
  )
}

export default ChipToggle
