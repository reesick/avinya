import api from './api'
import { Quiz } from '../types'

export interface QuizQuestionItem {
  id: string
  question: string
  options: string[]
  concept?: string
  explanation?: string
}

export interface QuizResponse {
  id: string
  videoId: string
  questions: QuizQuestionItem[]
  difficulty?: string
}

export interface QuizSubmitPayload {
  quiz_id: string
  answers: number[]
  time_taken: number
}

export interface QuizSubmitResponse {
  result_id: string
  score: number
  correct_answers: number
  total_questions: number
  time_taken: number
  detailed_results: Array<{
    question: string
    your_answer: string
    correct_answer: string
    is_correct: boolean
    explanation: string
  }>
}

export const quizService = {
  async getQuiz(videoId: string): Promise<Quiz> {
    try {
      const response = await api.get<QuizResponse>(`/quizzes/video/${videoId}`)
      const data = response.data
      
      // Transform to frontend Quiz format
      return {
        id: data.id,
        videoId: data.videoId,
        questions: data.questions.map((q) => ({
          id: q.id,
          question: q.question,
          options: q.options,
          correctAnswer: -1, // Server doesn't send this
          concept: q.concept,
          explanation: q.explanation || '',
        })),
      }
    } catch (error: any) {
      console.error('Error fetching quiz:', error)
      throw new Error(error.response?.data?.detail || 'Failed to fetch quiz')
    }
  },

  async generateQuiz(videoId: string, numQuestions: number = 5): Promise<QuizResponse> {
    try {
      const response = await api.post<QuizResponse>(`/quizzes/generate/${videoId}`, null, {
        params: { num_questions: numQuestions }
      })
      return response.data
    } catch (error: any) {
      console.error('Error generating quiz:', error)
      throw new Error(error.response?.data?.detail || 'Failed to generate quiz')
    }
  },

  async submitQuiz(payload: QuizSubmitPayload): Promise<QuizSubmitResponse> {
    try {
      const response = await api.post<QuizSubmitResponse>('/quizzes/submit', payload)
      return response.data
    } catch (error: any) {
      console.error('Error submitting quiz:', error)
      throw new Error(error.response?.data?.detail || 'Failed to submit quiz')
    }
  },

  async getQuizHistory(limit: number = 10) {
    try {
      const response = await api.get('/quizzes/history', { params: { limit } })
      return response.data
    } catch (error: any) {
      console.error('Error fetching quiz history:', error)
      throw new Error(error.response?.data?.detail || 'Failed to fetch quiz history')
    }
  },
}
