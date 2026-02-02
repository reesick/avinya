export interface UserProfile {
  name: string
  interests: string[]
  goals: string[]
  preferredLevel: 'beginner' | 'intermediate' | 'advanced'
  timeAvailability: string
  learningStyle?: string
}

export interface Video {
  id: string
  title: string
  description: string
  youtubeId: string
  duration: number
  topic: string
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  thumbnailUrl?: string
  notes?: string
}

export interface QuizQuestion {
  id: string
  question: string
  options: string[]
  correctAnswer: number
  explanation?: string
  concept?: string
}

export interface Quiz {
  id: string
  videoId: string
  questions: QuizQuestion[]
}

export interface QuizResult {
  quizId: string
  videoId: string
  score: number
  totalQuestions: number
  correctAnswers: number
  wrongConcepts: string[]
  completedAt: Date
  answers: number[]
}

export interface RoadmapStep {
  id: string
  title: string
  description: string
  topics: string[]
  estimatedTime: string
  isCompleted: boolean
  isActive: boolean
  videos: string[]
}

export interface Analytics {
  timeSpentPerTopic: { topic: string; hours: number }[]
  quizScoreTrend: { date: string; score: number }[]
  learningStreak: number
  totalHoursLearned: number
  averageQuizScore: number
  completedVideos: number
  totalVideos: number
}

export interface LearningContextType {
  userProfile: UserProfile | null
  currentVideo: Video | null
  roadmap: RoadmapStep[]
  recommendations: Video[]
  quizResults: QuizResult[]
  analytics: Analytics
  updateOnboarding: (data: UserProfile) => void
  completeLesson: (videoId: string, understanding: 'understood' | 'somewhat' | 'need-help') => void
  submitQuiz: (quizResult: QuizResult) => void
  setCurrentVideo: (video: Video | null) => void
}
