import { mockVideos } from '../data/mockVideos'
import { mockQuizzes } from '../data/mockQuizzes'
import { mockRoadmap } from '../data/mockRoadmap'
import { mockAnalytics } from '../data/mockAnalytics'

// Simulate API delay
const delay = (ms: number = 500) => new Promise(resolve => setTimeout(resolve, ms))

export const api = {
  getVideos: async () => {
    await delay()
    return { data: mockVideos }
  },

  getVideoById: async (id: string) => {
    await delay()
    const video = mockVideos.find(v => v.id === id)
    if (!video) throw new Error('Video not found')
    return { data: video }
  },

  getQuizByVideoId: async (videoId: string) => {
    await delay()
    const quiz = mockQuizzes.find(q => q.videoId === videoId)
    if (!quiz) throw new Error('Quiz not found')
    return { data: quiz }
  },

  getRoadmap: async () => {
    await delay()
    return { data: mockRoadmap }
  },

  getAnalytics: async () => {
    await delay()
    return { data: mockAnalytics }
  },

  getRecommendations: async (interests: string[]) => {
    await delay()
    const filtered = mockVideos.filter(video =>
      interests.some(interest =>
        video.topic.toLowerCase().includes(interest.toLowerCase())
      )
    )
    return { data: filtered.length > 0 ? filtered : mockVideos.slice(0, 4) }
  },
}
