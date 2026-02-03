import { useState } from 'react'
import { QuizQuestion as QuizQuestionType } from '../types'
import Button from './Button'

interface QuizQuestionProps {
  question: QuizQuestionType
  questionNumber: number
  totalQuestions: number
  onAnswer: (answer: number) => void
  selectedAnswer?: number
}

const QuizQuestion = ({
  question,
  questionNumber,
  totalQuestions,
  onAnswer,
  selectedAnswer,
}: QuizQuestionProps) => {
  const [selected, setSelected] = useState<number | null>(selectedAnswer !== undefined && selectedAnswer >= 0 ? selectedAnswer : null)

  const handleSelect = (index: number) => {
    setSelected(index)
  }

  const handleSubmit = () => {
    if (selected !== null) {
      onAnswer(selected)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-gray-500">
          Question {questionNumber} of {totalQuestions}
        </span>
      </div>

      <h3 className="text-xl font-semibold text-gray-900">{question.question}</h3>

      <div className="space-y-3">
        {question.options.map((option, index) => {
          const isSelected = selected === index

          return (
            <button
              key={index}
              onClick={() => handleSelect(index)}
              className={`w-full text-left p-4 rounded-lg border-2 transition-all ${
                isSelected
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-gray-200 hover:border-primary-300 bg-white'
              } cursor-pointer`}
            >
              <div className="flex items-start gap-3">
                <div
                  className={`w-6 h-6 rounded-full border-2 flex items-center justify-center flex-shrink-0 mt-0.5 ${
                    isSelected
                      ? 'border-primary-500 bg-primary-500'
                      : 'border-gray-300'
                  }`}
                >
                  {isSelected && (
                    <div className="w-2 h-2 bg-white rounded-full" />
                  )}
                </div>
                <span className="text-gray-900">{option}</span>
              </div>
            </button>
          )
        })}
      </div>

      <Button
        onClick={handleSubmit}
        disabled={selected === null}
        fullWidth
        size="lg"
      >
        {questionNumber === totalQuestions ? 'Submit Quiz' : 'Next Question'}
      </Button>
    </div>
  )
}

export default QuizQuestion
