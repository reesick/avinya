import { CATEGORIES } from '../../utils/constants'

interface CategoryFilterProps {
  activeCategory: string
  onChange: (category: string) => void
}

const CategoryFilter = ({ activeCategory, onChange }: CategoryFilterProps) => {
  return (
    <div className="flex gap-2 flex-wrap">
      {['All', ...CATEGORIES].map((category) => (
        <button
          key={category}
          onClick={() => onChange(category)}
          className={`px-4 py-2 rounded-full text-sm font-medium ${
            activeCategory === category
              ? 'bg-primary-600 text-white'
              : 'bg-white border border-gray-200 text-gray-600'
          }`}
        >
          {category}
        </button>
      ))}
    </div>
  )
}

export default CategoryFilter
