import { QuizResult } from '../types'
import Button from './Button'
import Card from './Card'
import { Trophy, TrendingUp, AlertCircle } from 'lucide-react'

interface QuizSummaryProps {
  result: QuizResult
  onRetry?: () => void
  onContinue?: () => void
}

const QuizSummary = ({ result, onRetry, onContinue }: QuizSummaryProps) => {
  const percentage = Math.round((result.score / result.totalQuestions) * 100)
  const passed = percentage >= 70

  return (
    <div className="space-y-6">
      <Card className="p-8 text-center">
        <div
          className={`w-20 h-20 mx-auto rounded-full flex items-center justify-center mb-4 ${
            passed ? 'bg-green-100' : 'bg-yellow-100'
          }`}
        >
          <Trophy
            className={`w-10 h-10 ${passed ? 'text-green-600' : 'text-yellow-600'}`}
          />
        </div>

        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          {passed ? 'Great Job!' : 'Keep Practicing!'}
        </h2>
        <p className="text-gray-600 mb-6">
          You scored {result.correctAnswers} out of {result.totalQuestions} questions correctly
        </p>

        <div className="inline-flex items-center justify-center w-32 h-32 rounded-full bg-gradient-to-br from-primary-400 to-primary-600 text-white mb-4">
          <div className="text-center">
            <div className="text-4xl font-bold">{percentage}%</div>
            <div className="text-sm">Score</div>
          </div>
        </div>
      </Card>

      {result.wrongConcepts.length > 0 && (
        <Card className="p-6">
          <div className="flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <h3 className="font-semibold text-gray-900 mb-2">
                Areas to Review
              </h3>
              <ul className="space-y-1">
                {result.wrongConcepts.map((concept, index) => (
                  <li key={index} className="text-sm text-gray-600 flex items-center gap-2">
                    <span className="w-1.5 h-1.5 bg-yellow-500 rounded-full"></span>
                    {concept}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </Card>
      )}

      <Card className="p-6 bg-gradient-to-br from-primary-50 to-blue-50">
        <div className="flex items-start gap-3">
          <TrendingUp className="w-5 h-5 text-primary-600 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-semibold text-gray-900 mb-1">Keep Learning!</h3>
            <p className="text-sm text-gray-600">
              {passed
                ? "You're making great progress! Continue to the next lesson or review the concepts you found challenging."
                : 'Review the material and try again. Practice makes perfect!'}
            </p>
          </div>
        </div>
      </Card>

      <div className="flex gap-3">
        {onRetry && (
          <Button variant="outline" onClick={onRetry} fullWidth>
            Retry Quiz
          </Button>
        )}
        {onContinue && (
          <Button onClick={onContinue} fullWidth>
            Continue Learning
          </Button>
        )}
      </div>
    </div>
  )
}

export default QuizSummary
