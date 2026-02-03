import { useQuery } from '@tanstack/react-query'
import { recommendationService } from '../services/recommendationService'

export const useRecommendations = (userId: string) => {
  return useQuery({
    queryKey: ['recommendations', userId],
    queryFn: () => recommendationService.getRecommendations(userId),
    enabled: Boolean(userId),
    staleTime: 1000 * 60 * 60,
    gcTime: 1000 * 60 * 60 * 2,
  })
}
