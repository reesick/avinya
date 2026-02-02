import { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import {
  UserProfile,
  Video,
  RoadmapStep,
  QuizResult,
  Analytics,
  LearningContextType,
} from '../types'
import { mockVideos } from '../data/mockVideos'
import { mockRoadmap } from '../data/mockRoadmap'
import { mockAnalytics } from '../data/mockAnalytics'

const LearningContext = createContext<LearningContextType | undefined>(undefined)

export const useLearning = () => {
  const context = useContext(LearningContext)
  if (!context) {
    throw new Error('useLearning must be used within LearningProvider')
  }
  return context
}

interface LearningProviderProps {
  children: ReactNode
}

export const LearningProvider = ({ children }: LearningProviderProps) => {
  const [userProfile, setUserProfile] = useState<UserProfile | null>(() => {
    const saved = localStorage.getItem('userProfile')
    return saved ? JSON.parse(saved) : null
  })

  const [currentVideo, setCurrentVideo] = useState<Video | null>(null)
  const [roadmap, setRoadmap] = useState<RoadmapStep[]>(mockRoadmap)
  const [recommendations, setRecommendations] = useState<Video[]>(mockVideos.slice(0, 6))
  const [quizResults, setQuizResults] = useState<QuizResult[]>(() => {
    const saved = localStorage.getItem('quizResults')
    return saved ? JSON.parse(saved) : []
  })
  const [analytics, setAnalytics] = useState<Analytics>(mockAnalytics)

  useEffect(() => {
    if (userProfile) {
      localStorage.setItem('userProfile', JSON.stringify(userProfile))
      
      // Update recommendations based on user interests
      const filtered = mockVideos.filter(video =>
        userProfile.interests.some(interest =>
          video.topic.toLowerCase().includes(interest.toLowerCase())
        )
      )
      setRecommendations(filtered.length > 0 ? filtered.slice(0, 6) : mockVideos.slice(0, 6))
    }
  }, [userProfile])

  useEffect(() => {
    localStorage.setItem('quizResults', JSON.stringify(quizResults))
    
    // Update analytics when quiz results change
    if (quizResults.length > 0) {
      const totalScore = quizResults.reduce((sum, result) => sum + result.score, 0)
      const avgScore = Math.round((totalScore / quizResults.length) * 100) / 100
      
      setAnalytics(prev => ({
        ...prev,
        averageQuizScore: avgScore,
        quizScoreTrend: quizResults.slice(-10).map(r => ({
          date: new Date(r.completedAt).toLocaleDateString(),
          score: r.score,
        })),
      }))
    }
  }, [quizResults])

  const updateOnboarding = (data: UserProfile) => {
    setUserProfile(data)
  }

  const completeLesson = (videoId: string, understanding: 'understood' | 'somewhat' | 'need-help') => {
    console.log(`Lesson ${videoId} completed with understanding: ${understanding}`)
    
    // Update roadmap progress
    setRoadmap(prev =>
      prev.map(step => {
        if (step.videos.includes(videoId)) {
          const allCompleted = step.videos.every(vid => vid === videoId || 
            quizResults.some(qr => qr.videoId === vid))
          return { ...step, isCompleted: allCompleted }
        }
        return step
      })
    )

    // Update analytics
    setAnalytics(prev => ({
      ...prev,
      completedVideos: prev.completedVideos + 1,
      totalHoursLearned: prev.totalHoursLearned + 0.5,
    }))
  }

  const submitQuiz = (quizResult: QuizResult) => {
    setQuizResults(prev => [...prev, quizResult])
  }

  const value: LearningContextType = {
    userProfile,
    currentVideo,
    roadmap,
    recommendations,
    quizResults,
    analytics,
    updateOnboarding,
    completeLesson,
    submitQuiz,
    setCurrentVideo,
  }

  return <LearningContext.Provider value={value}>{children}</LearningContext.Provider>
}
