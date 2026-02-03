interface QuizQuestionProps {
  question: {
    question_id: string
    text: string
    options: string[]
  }
  selected?: number
  onSelect: (value: number) => void
}

const QuizQuestion = ({ question, selected, onSelect }: QuizQuestionProps) => {
  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900">{question.text}</h3>
      <div className="space-y-2">
        {question.options.map((option, index) => (
          <button
            key={option}
            onClick={() => onSelect(index)}
            className={`w-full text-left px-4 py-3 rounded-lg border-2 transition ${
              selected === index
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-200 hover:border-primary-300'
            }`}
          >
            {option}
          </button>
        ))}
      </div>
    </div>
  )
}

export default QuizQuestion
