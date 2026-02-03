import { calculateScore } from '../../utils/calculateScore'

interface QuizResultsProps {
  correct: number
  total: number
}

const QuizResults = ({ correct, total }: QuizResultsProps) => {
  const score = calculateScore(correct, total)

  return (
    <div className="bg-green-50 border border-green-200 rounded-xl p-4">
      <h3 className="font-semibold text-gray-900 mb-1">Quiz Results</h3>
      <p className="text-sm text-gray-600">
        You scored <span className="font-semibold text-green-700">{score}%</span> ({correct}/{total})
      </p>
    </div>
  )
}

export default QuizResults
