import { useMemo } from 'react'
import { useVideoStore } from '../store/videoStore'

export const useProgress = () => {
  const { watchProgress } = useVideoStore()

  const progressLabel = useMemo(() => {
    return `${Math.round(watchProgress)}%`
  }, [watchProgress])

  return { watchProgress, progressLabel }
}
