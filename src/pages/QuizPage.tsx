import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useLearning } from '../contexts/LearningContext'
import { api } from '../api/mockApi'
import { Quiz, QuizResult } from '../types'
import Card from '../components/Card'
import Button from '../components/Button'
import QuizQuestion from '../components/QuizQuestion'
import QuizSummary from '../components/QuizSummary'
import { ArrowLeft } from 'lucide-react'

const QuizPage = () => {
  const { videoId } = useParams<{ videoId: string }>()
  const navigate = useNavigate()
  const { submitQuiz } = useLearning()
  
  const [quiz, setQuiz] = useState<Quiz | null>(null)
  const [loading, setLoading] = useState(true)
  const [currentQuestion, setCurrentQuestion] = useState(0)
  const [answers, setAnswers] = useState<number[]>([])
  const [showFeedback, setShowFeedback] = useState(false)
  const [quizComplete, setQuizComplete] = useState(false)
  const [result, setResult] = useState<QuizResult | null>(null)

  useEffect(() => {
    const loadQuiz = async () => {
      if (!videoId) return
      
      try {
        const response = await api.getQuizByVideoId(videoId)
        setQuiz(response.data)
        setAnswers(new Array(response.data.questions.length).fill(-1))
      } catch (error) {
        console.error('Failed to load quiz:', error)
      } finally {
        setLoading(false)
      }
    }

    loadQuiz()
  }, [videoId])

  const handleAnswer = (answer: number) => {
    const newAnswers = [...answers]
    newAnswers[currentQuestion] = answer
    setAnswers(newAnswers)
    setShowFeedback(true)
  }

  const handleNext = () => {
    if (!quiz) return

    if (currentQuestion < quiz.questions.length - 1) {
      setCurrentQuestion(currentQuestion + 1)
      setShowFeedback(false)
    } else {
      // Calculate results
      const correctAnswers = answers.filter(
        (answer, index) => answer === quiz.questions[index].correctAnswer
      ).length

      const wrongConcepts = quiz.questions
        .filter((q, index) => answers[index] !== q.correctAnswer && q.concept)
        .map(q => q.concept!)

      const quizResult: QuizResult = {
        quizId: quiz.id,
        videoId: quiz.videoId,
        score: (correctAnswers / quiz.questions.length) * 100,
        totalQuestions: quiz.questions.length,
        correctAnswers,
        wrongConcepts,
        completedAt: new Date(),
        answers,
      }

      setResult(quizResult)
      submitQuiz(quizResult)
      setQuizComplete(true)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  if (!quiz) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600">Quiz not found</p>
        <Button onClick={() => navigate('/dashboard')} className="mt-4">
          Back to Dashboard
        </Button>
      </div>
    )
  }

  if (quizComplete && result) {
    return (
      <div className="max-w-2xl mx-auto">
        <button
          onClick={() => navigate(`/video/${videoId}`)}
          className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to lesson
        </button>
        
        <QuizSummary
          result={result}
          onRetry={() => {
            setCurrentQuestion(0)
            setAnswers(new Array(quiz.questions.length).fill(-1))
            setShowFeedback(false)
            setQuizComplete(false)
            setResult(null)
          }}
          onContinue={() => navigate('/dashboard')}
        />
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto">
      <button
        onClick={() => navigate(`/video/${videoId}`)}
        className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-6"
      >
        <ArrowLeft className="w-4 h-4" />
        Back to lesson
      </button>

      <Card className="p-8">
        <QuizQuestion
          question={quiz.questions[currentQuestion]}
          questionNumber={currentQuestion + 1}
          totalQuestions={quiz.questions.length}
          onAnswer={handleAnswer}
          showFeedback={showFeedback}
          selectedAnswer={answers[currentQuestion] !== -1 ? answers[currentQuestion] : undefined}
        />

        {showFeedback && (
          <Button
            onClick={handleNext}
            size="lg"
            fullWidth
            className="mt-6"
          >
            {currentQuestion < quiz.questions.length - 1 ? 'Next Question' : 'View Results'}
          </Button>
        )}
      </Card>
    </div>
  )
}

export default QuizPage
