import { useEffect, useRef } from 'react'
import videojs from 'video.js'
import 'video.js/dist/video-js.css'
import { useVideoPlayer } from '../../hooks/useVideoPlayer'
import { useUIStore } from '../../store/uiStore'

interface VideoPlayerProps {
  videoId: string
  videoUrl?: string
  youtubeId?: string
  source?: 'local' | 'youtube'
  duration?: number
}

const VideoPlayer = ({ videoId, videoUrl, youtubeId, source = 'local', duration = 0 }: VideoPlayerProps) => {
  const videoRef = useRef<HTMLVideoElement | null>(null)
  const playerRef = useRef<any>(null)
  const { intervalRef, logWatchMutation, setIsCompleted } = useVideoPlayer(videoId)
  const { openQuiz } = useUIStore()
  const startRef = useRef<number | null>(null)

  console.log('🎬 [VideoPlayer] Rendering with:', { videoId, videoUrl, youtubeId, source, duration })

  useEffect(() => {
    const isYoutube = source === 'youtube' && Boolean(youtubeId)
    
    console.log('🎬 [VideoPlayer] Effect running - isYoutube:', isYoutube)

    if (isYoutube) {
      console.log('🎬 [VideoPlayer] Setting up YouTube tracking for:', youtubeId)
      startRef.current = Date.now()
      intervalRef.current = window.setInterval(() => {
        const elapsed = Math.floor((Date.now() - (startRef.current || Date.now())) / 1000)
        const completion = duration > 0 ? Math.min((elapsed / duration) * 100, 100) : 0

        console.log('🎬 [VideoPlayer] YouTube watch log:', { elapsed, completion })
        logWatchMutation.mutate({
          video_id: videoId,
          watch_duration: elapsed,
          completion_percentage: Math.round(completion),
        })
      }, 10000)

      return () => {
        console.log('🎬 [VideoPlayer] Cleaning up YouTube interval')
        if (intervalRef.current) {
          window.clearInterval(intervalRef.current)
        }
      }
    }

    if (!videoRef.current || !videoUrl) {
      console.warn('🎬 [VideoPlayer] No video ref or URL:', { hasRef: !!videoRef.current, videoUrl })
      return
    }

    console.log('🎬 [VideoPlayer] Initializing video.js player with URL:', videoUrl)

    const player = videojs(videoRef.current, {
      controls: true,
      fluid: true,
      sources: [{ src: videoUrl, type: 'video/mp4' }],
    })

    playerRef.current = player

    intervalRef.current = window.setInterval(() => {
      const currentTime = player.currentTime() || 0
      const duration = player.duration() || 1
      const completion = (currentTime / (duration || 1)) * 100

      logWatchMutation.mutate({
        video_id: videoId,
        watch_duration: Math.floor(currentTime || 0),
        completion_percentage: Math.round(completion || 0),
      })
    }, 10000)

    player.on('ended', () => {
      console.log('✅ [VideoPlayer] Video ended, triggering quiz')
      setIsCompleted(true)
      logWatchMutation.mutate({
        video_id: videoId,
        watch_duration: Math.floor(player.duration() || 0),
        completion_percentage: 100,
      })
      setTimeout(() => {
        console.log('✅ [VideoPlayer] Opening quiz modal')
        openQuiz()
      }, 500)
    })

    return () => {
      if (intervalRef.current) {
        window.clearInterval(intervalRef.current)
      }
      player.dispose()
    }
  }, [duration, intervalRef, logWatchMutation, openQuiz, setIsCompleted, source, videoId, videoUrl, youtubeId])

  return (
    <div data-vjs-player>
      {source === 'youtube' && youtubeId ? (
        <div className="aspect-video w-full bg-slate-800 rounded-lg relative overflow-hidden">
          <iframe
            src={`https://www.youtube.com/embed/${youtubeId}?autoplay=0&modestbranding=1&rel=0`}
            title="YouTube video player"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
            allowFullScreen
            className="w-full h-full rounded-lg"
            onLoad={() => console.log('✅ [VideoPlayer] YouTube iframe loaded')}
            onError={(e) => console.error('❌ [VideoPlayer] YouTube iframe error:', e)}
          />
        </div>
      ) : (
        <video ref={videoRef} className="video-js vjs-default-skin" />
      )}
    </div>
  )
}

export default VideoPlayer

