import { useEffect, useRef, useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { interactionService } from '../services/interactionService'

export const useVideoPlayer = (_videoId: string) => {
  const [watchTime, setWatchTime] = useState(0)
  const [isCompleted, setIsCompleted] = useState(false)
  const intervalRef = useRef<number | null>(null)
  const queryClient = useQueryClient()

  const logWatchMutation = useMutation({
    mutationFn: async (data: {
      video_id: string
      watch_duration: number
      completion_percentage: number
    }) => {
      return interactionService.logWatch(data)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recommendations'] })
    },
  })

  useEffect(() => {
    return () => {
      if (intervalRef.current) {
        window.clearInterval(intervalRef.current)
      }
    }
  }, [])

  return {
    watchTime,
    isCompleted,
    setWatchTime,
    setIsCompleted,
    intervalRef,
    logWatchMutation,
  }
}
