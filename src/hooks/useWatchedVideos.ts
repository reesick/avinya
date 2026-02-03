import { useQuery } from '@tanstack/react-query'
import api from '../services/api'

interface WatchedVideo {
  video_id: string
  watch_duration: number
  completion_percentage: number
  watched_at: string
}

interface CompletedVideoResponse {
  video_id: string
  title: string
  category: string
  topic: string
  completion_percentage: number
  watch_duration: number
}

export const useWatchedVideos = (userId: string) => {
  return useQuery({
    queryKey: ['watched-videos', userId],
    queryFn: async () => {
      try {
        // Fetch watch history from backend (can be extended to show full video details)
        const response = await api.get(`/interactions/watched`)
        return response.data as CompletedVideoResponse[]
      } catch {
        return []
      }
    },
    enabled: Boolean(userId),
    staleTime: 1000 * 60 * 5, // 5 minutes
  })
}
