import axios from 'axios'

// Recommendation Engine runs on port 8001
const RECOMMENDATION_API_URL = 'http://localhost:8001/api'

const recommendationApi = axios.create({
  baseURL: RECOMMENDATION_API_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add token to requests if needed
recommendationApi.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

export interface RecommendationVideo {
  id: string
  title: string
  thumbnail_url?: string
  video_url?: string
  youtube_id?: string
  youtube_url?: string
  source?: 'local' | 'youtube'
  duration?: number
  category?: string
  difficulty?: string
}

export interface RecommendationItem {
  video: RecommendationVideo
  score: number
  reason: string
  strategy: string
  explanation: string
}

export interface RecommendationResponse {
  user_id: string
  recommendations: RecommendationItem[]
  count: number
  strategies_used: string[]
}

export const recommendationService = {
  async getRecommendations(userId: string, limit: number = 6): Promise<RecommendationResponse> {
    try {
      const response = await recommendationApi.get<RecommendationResponse>(
        `/recommendations/for-user/${userId}`,
        {
          params: { limit },
        }
      )
      return response.data
    } catch (error: any) {
      console.error('Error fetching recommendations:', error)
      throw new Error(error.response?.data?.detail || 'Failed to fetch recommendations')
    }
  },

  async getSimilarVideos(videoId: string, limit: number = 5) {
    try {
      const response = await recommendationApi.get(`/recommendations/similar/${videoId}`, {
        params: { limit },
      })
      return response.data
    } catch (error: any) {
      console.error('Error fetching similar videos:', error)
      throw new Error(error.response?.data?.detail || 'Failed to fetch similar videos')
    }
  },

  async healthCheck() {
    try {
      const response = await recommendationApi.get('/health')
      return response.data
    } catch (error) {
      console.error('Recommendation engine health check failed:', error)
      return { status: 'unhealthy' }
    }
  },
}
