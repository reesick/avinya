import { useState } from 'react'
import { QuizQuestion as QuizQuestionType } from '../types'
import Button from './Button'
import { CheckCircle2, XCircle } from 'lucide-react'

interface QuizQuestionProps {
  question: QuizQuestionType
  questionNumber: number
  totalQuestions: number
  onAnswer: (answer: number) => void
  showFeedback?: boolean
  selectedAnswer?: number
}

const QuizQuestion = ({
  question,
  questionNumber,
  totalQuestions,
  onAnswer,
  showFeedback = false,
  selectedAnswer,
}: QuizQuestionProps) => {
  const [selected, setSelected] = useState<number | null>(selectedAnswer ?? null)

  const handleSelect = (index: number) => {
    if (showFeedback) return // Don't allow changes after feedback
    setSelected(index)
  }

  const handleSubmit = () => {
    if (selected !== null) {
      onAnswer(selected)
    }
  }

  const isCorrect = selected === question.correctAnswer

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-gray-500">
          Question {questionNumber} of {totalQuestions}
        </span>
        {showFeedback && (
          <span className={`flex items-center gap-1 text-sm font-semibold ${
            isCorrect ? 'text-green-600' : 'text-red-600'
          }`}>
            {isCorrect ? (
              <>
                <CheckCircle2 className="w-4 h-4" />
                Correct
              </>
            ) : (
              <>
                <XCircle className="w-4 h-4" />
                Incorrect
              </>
            )}
          </span>
        )}
      </div>

      <h3 className="text-xl font-semibold text-gray-900">{question.question}</h3>

      <div className="space-y-3">
        {question.options.map((option, index) => {
          const isSelected = selected === index
          const isCorrectAnswer = index === question.correctAnswer
          const showCorrect = showFeedback && isCorrectAnswer
          const showIncorrect = showFeedback && isSelected && !isCorrect

          return (
            <button
              key={index}
              onClick={() => handleSelect(index)}
              disabled={showFeedback}
              className={`w-full text-left p-4 rounded-lg border-2 transition-all ${
                showCorrect
                  ? 'border-green-500 bg-green-50'
                  : showIncorrect
                  ? 'border-red-500 bg-red-50'
                  : isSelected
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-gray-200 hover:border-primary-300 bg-white'
              } ${showFeedback ? 'cursor-default' : 'cursor-pointer'}`}
            >
              <div className="flex items-start gap-3">
                <div
                  className={`w-6 h-6 rounded-full border-2 flex items-center justify-center flex-shrink-0 mt-0.5 ${
                    showCorrect
                      ? 'border-green-500 bg-green-500'
                      : showIncorrect
                      ? 'border-red-500 bg-red-500'
                      : isSelected
                      ? 'border-primary-500 bg-primary-500'
                      : 'border-gray-300'
                  }`}
                >
                  {(isSelected || showCorrect) && (
                    <div className="w-2 h-2 bg-white rounded-full" />
                  )}
                </div>
                <span className="text-gray-900">{option}</span>
              </div>
            </button>
          )
        })}
      </div>

      {showFeedback && question.explanation && (
        <div className="mt-4 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <p className="text-sm text-blue-900">
            <strong>Explanation:</strong> {question.explanation}
          </p>
        </div>
      )}

      {!showFeedback && (
        <Button
          onClick={handleSubmit}
          disabled={selected === null}
          fullWidth
          size="lg"
        >
          Submit Answer
        </Button>
      )}
    </div>
  )
}

export default QuizQuestion
