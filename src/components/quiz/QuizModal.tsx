import { useEffect, useState } from 'react'
import { X } from 'lucide-react'
import { useUIStore } from '../../store/uiStore'
import { useQuiz } from '../../hooks/useQuiz'
import QuizQuestion from './QuizQuestion'
import QuizResults from './QuizResults'
import WeakTopics from './WeakTopics'

interface QuizModalProps {
  videoId: string
}

const QuizModal = ({ videoId }: QuizModalProps) => {
  const { quizModalOpen, closeQuiz } = useUIStore()
  const { quizQuery, submitQuizMutation } = useQuiz(videoId)
  const [answers, setAnswers] = useState<Record<string, number>>({})
  const [submitted, setSubmitted] = useState(false)
  const [quizData, setQuizData] = useState<any>(null)
  const [isGenerating, setIsGenerating] = useState(false)
  const [submissionResult, setSubmissionResult] = useState<any>(null)
  const [analytics, setAnalytics] = useState<any>(null)
  const [analyticsError, setAnalyticsError] = useState<string | null>(null)
  const [loadingAnalytics, setLoadingAnalytics] = useState(false)

  console.log('🎯 [QuizModal] Modal state:', { quizModalOpen, videoId })

  // Generate quiz when modal opens
  useEffect(() => {
    if (quizModalOpen && !quizData && !isGenerating) {
      console.log('🎯 [QuizModal] Generating quiz for video:', videoId)
      setIsGenerating(true)
      
      fetch(`http://localhost:8000/api/quizzes/generate/${videoId}?num_questions=5`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json',
        },
      })
        .then(res => res.json())
        .then(data => {
          console.log('✅ [QuizModal] Quiz generated:', data)
          setQuizData(data)
          setIsGenerating(false)
        })
        .catch(err => {
          console.error('❌ [QuizModal] Failed to generate quiz:', err)
          setIsGenerating(false)
        })
    }
  }, [quizModalOpen, videoId, quizData, isGenerating])

  useEffect(() => {
    if (!quizModalOpen) {
      setAnswers({})
      setSubmitted(false)
      setQuizData(null)
      setSubmissionResult(null)
      setAnalytics(null)
      setAnalyticsError(null)
    }
  }, [quizModalOpen])

  if (!quizModalOpen) return null

  const handleSubmit = async () => {
    if (!quizData) return
    
    console.log('🎯 [QuizModal] Submitting quiz:', { videoId, answers })
    
    const answersArray = quizData.questions.map((_: any, index: number) => answers[index] ?? -1)
    
    try {
      const response = await fetch('http://localhost:8000/api/quizzes/submit', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          quiz_id: quizData.quiz_id,
          answers: answersArray,
          time_taken: 120, // TODO: track actual time
        }),
      })
      
      const result = await response.json()
      console.log('✅ [QuizModal] Quiz submitted:', result)
      setSubmissionResult(result)
      setSubmitted(true)
      
      // Fetch XGBoost performance analytics
      console.log('🎯 [QuizModal] Fetching XGBoost analytics...')
      setLoadingAnalytics(true)
      setAnalyticsError(null)
      
      try {
        const analyticsResponse = await fetch('http://localhost:8000/api/quizzes/analytics/performance', {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
          },
        })
        
        if (!analyticsResponse.ok) {
          const errorData = await analyticsResponse.json().catch(() => ({}))
          const message = errorData?.detail || 'Analytics unavailable yet'
          console.warn('⚠️ [QuizModal] Analytics error:', message)
          setAnalytics(null)
          setAnalyticsError(message)
        } else {
          const analyticsData = await analyticsResponse.json()
          console.log('✅ [QuizModal] XGBoost analytics received:', analyticsData)
          setAnalytics(analyticsData)
        }
      } catch (analyticsError) {
        console.error('❌ [QuizModal] Failed to fetch analytics:', analyticsError)
        setAnalyticsError('Analytics unavailable yet')
      } finally {
        setLoadingAnalytics(false)
      }
      
      return result
    } catch (error) {
      console.error('❌ [QuizModal] Failed to submit quiz:', error)
    }
  }

  const correctAnswers = quizData?.questions.filter((_: any, index: number) => {
    const userAnswer = answers[index]
    return quizData.questions[index]?.correctAnswer === userAnswer
  }).length || 0

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="bg-gradient-to-br from-slate-800 to-slate-900 rounded-2xl shadow-2xl w-full max-w-4xl max-h-[90vh] overflow-y-auto border border-slate-700">
        <div className="sticky top-0 bg-gradient-to-br from-slate-800 to-slate-900 z-10 flex items-center justify-between p-6 border-b border-slate-700">
          <div>
            <h2 className="text-2xl font-bold text-white">Quick Quiz</h2>
            <p className="text-sm text-gray-400 mt-1">Test your understanding with AI-powered performance tracking</p>
          </div>
          <button 
            onClick={closeQuiz} 
            className="p-2 rounded-lg hover:bg-slate-700 transition-colors"
          >
            <X className="w-5 h-5 text-gray-400" />
          </button>
        </div>

        <div className="p-6 space-y-6">
          {isGenerating && (
            <div className="flex items-center justify-center py-12">
              <div className="text-center space-y-4">
                <div className="w-12 h-12 border-4 border-purple-500 border-t-transparent rounded-full animate-spin mx-auto"></div>
                <p className="text-gray-300">Generating quiz questions...</p>
              </div>
            </div>
          )}
          
          {quizData && quizData.questions && quizData.questions.map((question: any, index: number) => (
            <div key={index} className="bg-slate-800/50 rounded-lg p-5 border border-slate-700">
              <p className="text-white font-medium mb-4">
                <span className="text-purple-400 mr-2">Q{index + 1}.</span>
                {question.text}
              </p>
              <div className="space-y-2">
                {question.options?.map((option: string, optionIndex: number) => (
                  <button
                    key={optionIndex}
                    onClick={() => setAnswers(prev => ({ ...prev, [index]: optionIndex }))}
                    disabled={submitted}
                    className={`w-full text-left p-4 rounded-lg border transition-all ${
                      answers[index] === optionIndex
                        ? 'bg-purple-500/20 border-purple-500 text-white'
                        : 'bg-slate-700/30 border-slate-600 text-gray-300 hover:bg-slate-700/50'
                    } ${submitted ? 'cursor-not-allowed opacity-60' : 'cursor-pointer'}`}
                  >
                    <span className="font-medium mr-2">{String.fromCharCode(65 + optionIndex)}.</span>
                    {option}
                  </button>
                ))}
              </div>
            </div>
          ))}

          {submitted && quizData && submissionResult && (
            <div className="space-y-6">
              {/* Quiz Results */}
              <div className="bg-gradient-to-r from-green-500/10 to-blue-500/10 rounded-lg p-6 border border-green-500/30">
                <h3 className="text-xl font-bold text-white mb-2">Quiz Results</h3>
                <p className="text-gray-300 mb-4">
                  You got <span className="text-green-400 font-bold">{correctAnswers}</span> out of{' '}
                  <span className="font-bold">{quizData.questions.length}</span> correct!
                </p>
                <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-gradient-to-r from-green-500 to-blue-500 transition-all duration-1000"
                    style={{ width: `${(correctAnswers / quizData.questions.length) * 100}%` }}
                  />
                </div>
              </div>

              {/* XGBoost Performance Analytics */}
              {loadingAnalytics && (
                <div className="bg-slate-800/50 rounded-lg p-6 border border-slate-700">
                  <div className="flex items-center justify-center py-8">
                    <div className="text-center space-y-3">
                      <div className="w-10 h-10 border-4 border-purple-500 border-t-transparent rounded-full animate-spin mx-auto"></div>
                      <p className="text-gray-300">Analyzing your performance with XGBoost ML...</p>
                    </div>
                  </div>
                </div>
              )}

              {analyticsError && !loadingAnalytics && (
                <div className="bg-slate-800/50 rounded-lg p-6 border border-slate-700">
                  <p className="text-sm text-gray-300">{analyticsError}</p>
                </div>
              )}

              {analytics && !loadingAnalytics && (
                <div className="space-y-4">
                  {/* Prediction Card */}
                  <div className="bg-gradient-to-br from-purple-500/10 to-pink-500/10 rounded-lg p-6 border border-purple-500/30">
                    <div className="flex items-start gap-4">
                      <div className="flex-1">
                        <h3 className="text-lg font-bold text-white mb-2">🤖 AI Performance Prediction</h3>
                        <p className="text-gray-300 text-sm mb-3">
                          Based on XGBoost machine learning analysis of your quiz history
                        </p>
                        
                        <div className="grid grid-cols-2 gap-4 mb-4">
                          <div className="bg-slate-800/50 rounded-lg p-4">
                            <p className="text-xs text-gray-400 mb-1">Predicted Next Score</p>
                            <p className="text-2xl font-bold text-purple-400">
                              {typeof analytics.predicted_score === 'number'
                                ? `${analytics.predicted_score.toFixed(1)}%`
                                : 'N/A'}
                            </p>
                          </div>
                          <div className="bg-slate-800/50 rounded-lg p-4">
                            <p className="text-xs text-gray-400 mb-1">Performance Level</p>
                            {(() => {
                              const categoryRaw = analytics.performance_category
                              const category = typeof categoryRaw === 'string' ? categoryRaw.toLowerCase() : ''
                              const label = typeof categoryRaw === 'string' && categoryRaw.length > 0
                                ? categoryRaw.charAt(0).toUpperCase() + categoryRaw.slice(1)
                                : 'N/A'
                              const colorClass =
                                category === 'excellent' ? 'text-green-400' :
                                category === 'good' ? 'text-blue-400' :
                                category === 'average' ? 'text-yellow-400' :
                                category === 'needs improvement' ? 'text-red-400' :
                                'text-gray-300'
                              return (
                                <p className={`text-lg font-bold ${colorClass}`}>
                                  {label}
                                </p>
                              )
                            })()}
                          </div>
                        </div>

                        {analytics.recommendation && (
                          <div className="bg-slate-800/50 rounded-lg p-4">
                            <p className="text-xs text-gray-400 mb-1">💡 Recommendation</p>
                            <p className="text-sm text-gray-200">{analytics.recommendation}</p>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Performance Distribution Chart */}
                  {analytics.histogram && (
                    <div className="bg-slate-800/50 rounded-lg p-6 border border-slate-700">
                      <h4 className="text-white font-semibold mb-3">📊 Performance Distribution</h4>
                      <p className="text-xs text-gray-400 mb-4">
                        Your performance compared to all users (with 95% confidence interval)
                      </p>
                      <img 
                        src={`data:image/png;base64,${analytics.histogram}`}
                        alt="Performance Distribution"
                        className="w-full rounded-lg"
                      />
                    </div>
                  )}

                  {/* Progress Over Time Chart */}
                  {analytics.progress_chart && (
                    <div className="bg-slate-800/50 rounded-lg p-6 border border-slate-700">
                      <h4 className="text-white font-semibold mb-3">📈 Your Learning Progress</h4>
                      <p className="text-xs text-gray-400 mb-4">
                        Score trend over time with linear regression prediction
                      </p>
                      <img 
                        src={`data:image/png;base64,${analytics.progress_chart}`}
                        alt="Progress Chart"
                        className="w-full rounded-lg"
                      />
                    </div>
                  )}
                </div>
              )}

              {/* Detailed Answer Explanations */}
              {submissionResult.detailed_results && (
                <div className="bg-slate-800/50 rounded-lg p-6 border border-slate-700">
                  <h4 className="text-white font-semibold mb-4">📝 Detailed Explanations</h4>
                  <div className="space-y-4">
                    {submissionResult.detailed_results.map((result: any, index: number) => (
                      <div key={index} className={`p-4 rounded-lg border ${
                        result.is_correct 
                          ? 'bg-green-500/10 border-green-500/30' 
                          : 'bg-red-500/10 border-red-500/30'
                      }`}>
                        <div className="flex items-start gap-2 mb-2">
                          <span className={`text-xl ${result.is_correct ? '✅' : '❌'}`}>
                            {result.is_correct ? '✅' : '❌'}
                          </span>
                          <div className="flex-1">
                            <p className="text-white font-medium">{result.question}</p>
                            <p className="text-sm text-gray-400 mt-1">
                              Your answer: <span className={result.is_correct ? 'text-green-400' : 'text-red-400'}>
                                {result.your_answer}
                              </span>
                            </p>
                            {!result.is_correct && (
                              <p className="text-sm text-gray-400">
                                Correct answer: <span className="text-green-400">{result.correct_answer}</span>
                              </p>
                            )}
                            <p className="text-sm text-gray-300 mt-2 italic">
                              💡 {result.explanation}
                            </p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {!submitted && quizData && (
            <button
              onClick={handleSubmit}
              disabled={Object.keys(answers).length < quizData.questions.length}
              className="w-full py-4 bg-gradient-to-r from-purple-500 to-pink-600 text-white rounded-lg font-semibold hover:from-purple-600 hover:to-pink-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg hover:shadow-purple-500/50"
            >
              Submit Quiz
            </button>
          )}
          
          {submitted && (
            <button
              onClick={closeQuiz}
              className="w-full py-4 bg-slate-700 text-white rounded-lg font-semibold hover:bg-slate-600 transition-all"
            >
              Close
            </button>
          )}
        </div>
      </div>
    </div>
  )
}

export default QuizModal
