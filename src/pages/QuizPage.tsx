import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useLearning } from '../contexts/LearningContext'
import { quizService } from '../services/quizService'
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
  const [error, setError] = useState<string | null>(null)
  const [currentQuestion, setCurrentQuestion] = useState(0)
  const [answers, setAnswers] = useState<number[]>([])
  const [quizComplete, setQuizComplete] = useState(false)
  const [result, setResult] = useState<QuizResult | null>(null)
  const [startTime] = useState(Date.now())

  useEffect(() => {
    const loadQuiz = async () => {
      if (!videoId) return
      
      try {
        setLoading(true)
        setError(null)
        const quizData = await quizService.getQuiz(videoId)
        setQuiz(quizData)
        setAnswers(new Array(quizData.questions.length).fill(-1))
      } catch (error: any) {
        console.error('Failed to load quiz:', error)
        setError(error.message || 'Failed to load quiz. Please try again.')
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
    
    // Automatically move to next question or submit
    if (currentQuestion < (quiz?.questions.length || 0) - 1) {
      setCurrentQuestion(currentQuestion + 1)
    } else {
      // This is the last question, trigger submission
      handleSubmit(newAnswers)
    }
  }

  const handleSubmit = async (finalAnswers: number[]) => {
    if (!quiz) return

    try {
      const timeTaken = Math.floor((Date.now() - startTime) / 1000) // in seconds
      const response = await quizService.submitQuiz({
        quiz_id: quiz.id,
        answers: finalAnswers,
        time_taken: timeTaken,
      })

      // Create local result from backend response
      const quizResult: QuizResult = {
        quizId: quiz.id,
        videoId: quiz.videoId,
        score: response.score,
        totalQuestions: response.total_questions,
        correctAnswers: response.correct_answers,
        wrongConcepts: response.detailed_results
          .filter(r => !r.is_correct && quiz.questions.find(q => q.question === r.question)?.concept)
          .map(r => quiz.questions.find(q => q.question === r.question)?.concept!)
          .filter(Boolean),
        completedAt: new Date(),
        answers: finalAnswers,
      }

      setResult(quizResult)
      submitQuiz(quizResult)
      setQuizComplete(true)
    } catch (error: any) {
      console.error('Failed to submit quiz:', error)
      setError(error.message || 'Failed to submit quiz. Please try again.')
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  if (error || !quiz) {
    return (
      <div className="text-center py-12">
        <p className="text-red-600 mb-2">{error || 'Quiz not found'}</p>
        <p className="text-gray-600 mb-4 text-sm">
          {error ? 'The quiz may not exist for this video yet.' : 'Please generate a quiz first.'}
        </p>
        <div className="flex gap-4 justify-center">
          <Button 
            onClick={async () => {
              if (!videoId) return
              try {
                setLoading(true)
                setError(null)
                await quizService.generateQuiz(videoId, 5)
                const quizData = await quizService.getQuiz(videoId)
                setQuiz(quizData)
                setAnswers(new Array(quizData.questions.length).fill(-1))
              } catch (err: any) {
                setError(err.message || 'Failed to generate quiz')
              } finally {
                setLoading(false)
              }
            }}
            className="bg-primary-600 text-white"
          >
            Generate Quiz
          </Button>
          <Button onClick={() => navigate(`/video/${videoId}`)} variant="outline">
            Back to Video
          </Button>
        </div>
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
          onRetry={async () => {
            setLoading(true)
            setError(null)
            setQuizComplete(false)
            setResult(null)
            try {
              // Generate new quiz
              await quizService.generateQuiz(videoId!, 5)
              const quizData = await quizService.getQuiz(videoId!)
              setQuiz(quizData)
              setAnswers(new Array(quizData.questions.length).fill(-1))
              setCurrentQuestion(0)
            } catch (err: any) {
              setError(err.message || 'Failed to regenerate quiz')
            } finally {
              setLoading(false)
            }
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
          selectedAnswer={answers[currentQuestion]}
        />
      </Card>
    </div>
  )
}

export default QuizPage
