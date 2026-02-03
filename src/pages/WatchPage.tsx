import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { Film, Sparkles, ListVideo, ChevronRight } from 'lucide-react'
import VideoPlayer from '../components/video/VideoPlayer'
import NotePanel from '../components/video/NotePanel'
import QuizModal from '../components/quiz/QuizModal'
import { videoService, Video } from '../services/videoService'
import VideoGrid from '../components/video/VideoGrid'
import { mockVideos } from '../data/mockVideos'
import { useRecommendations } from '../hooks/useRecommendations'
import { useAuthStore } from '../store/authStore'
import { useUIStore } from '../store/uiStore'
import { interactionService } from '../services/interactionService'
import { resolveYouTubeId } from '../utils/video'

const WatchPage = () => {
  const { videoId = '3d02dc56-0f53-4edf-bee3-20b7ff55a282' } = useParams<{ videoId: string }>()
  const { user } = useAuthStore()
  const { openQuiz } = useUIStore()
  const [video, setVideo] = useState<Video | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const { data: recData } = useRecommendations(user?.id || '')

  useEffect(() => {
    const loadVideo = async () => {
      try {
        setLoading(true)
        setError('')
        console.log('🔵 Loading video:', videoId)
        
        const response = await videoService.getVideoById(videoId)
        console.log('✅ Video loaded:', response)
        setVideo(response)
      } catch (err: any) {
        console.error('❌ Failed to load video:', err)
        
        // Fallback to mock data if backend fails
        const mockVideo = mockVideos.find(v => v.id === videoId)
        if (mockVideo) {
          console.log('⚠️ Using mock video data')
          setVideo({
            id: mockVideo.id,
            title: mockVideo.title,
            description: mockVideo.description,
            category: mockVideo.topic,
            tags: [],
            duration: mockVideo.duration,
            difficulty: mockVideo.difficulty,
            video_url: mockVideo.youtubeId ? `https://www.youtube.com/watch?v=${mockVideo.youtubeId}` : undefined,
            youtube_id: mockVideo.youtubeId,
            youtube_url: mockVideo.youtubeId ? `https://www.youtube.com/watch?v=${mockVideo.youtubeId}` : undefined,
            source: 'youtube',
            thumbnail_url: mockVideo.thumbnailUrl,
            views: 0,
            avg_completion_rate: 0,
            avg_quiz_score: 0,
            upload_date: new Date().toISOString(),
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
          })
        } else {
          setError('Video not found')
        }
      } finally {
        setLoading(false)
      }
    }

    loadVideo()
  }, [videoId])

  useEffect(() => {
    if (!video?.id) return

    interactionService.logInteraction({
      video_id: video.id,
      interaction_type: 'view',
    }).catch(() => {
      // ignore interaction logging errors
    })
  }, [video?.id])

  if (loading) {
    return (
      <div className="min-h-[60vh] flex items-center justify-center">
        <div className="bg-white px-6 py-4 rounded-lg border border-gray-200 text-gray-700">
          <div className="flex items-center gap-3">
            <div className="w-5 h-5 border-2 border-gray-500 border-t-transparent rounded-full animate-spin"></div>
            Loading video...
          </div>
        </div>
      </div>
    )
  }

  if (error || !video) {
    return (
      <div className="min-h-[60vh] flex items-center justify-center">
        <div className="bg-white px-6 py-4 rounded-lg border border-gray-200 text-red-700">
          {error || 'Video not found'}
        </div>
      </div>
    )
  }

  const resolvedYouTubeId = resolveYouTubeId(video.youtube_id, video.youtube_url, video.video_url)
  const resolvedSource = resolvedYouTubeId ? 'youtube' : (video.source || 'local')

  return (
    <div className="space-y-8">
      <section className="bg-white rounded-lg border border-gray-200 p-6 md:p-8 relative overflow-hidden">
        <div className="absolute -top-10 -right-10 w-48 h-48 bg-gray-100 rounded-full blur-3xl animate-blob" />
        <div className="absolute -bottom-10 -left-10 w-48 h-48 bg-gray-200 rounded-full blur-3xl animate-blob-reverse" />
        <div className="relative flex items-center gap-3 mb-4">
          <div className="w-10 h-10 rounded-xl bg-gray-800 flex items-center justify-center">
            <Film size={20} className="text-white" />
          </div>
          <div>
            <p className="text-sm text-gray-600">Now Watching</p>
            <h1 className="text-2xl md:text-3xl font-bold text-gray-900">{video.title}</h1>
          </div>
        </div>
        <p className="text-sm text-gray-600 max-w-3xl">{video.description}</p>
      </section>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-white rounded-lg border border-gray-200 p-3">
            <VideoPlayer
              videoId={video.id}
              videoUrl={video.video_url}
              youtubeId={resolvedYouTubeId}
              source={resolvedSource}
              duration={video.duration}
            />
          </div>
          
          {/* Take Quiz Button */}
          <button
            onClick={() => {
              console.log('🎯 [WatchPage] Take Quiz button clicked')
              openQuiz()
            }}
            className="w-full py-3 px-6 bg-gray-900 hover:bg-gray-800 text-white font-semibold rounded-lg transition-all shadow-lg flex items-center justify-center gap-2"
          >
            <Sparkles size={20} />
            Take Quiz on This Video
          </button>
        </div>
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center gap-2 mb-3">
            <Sparkles size={16} className="text-gray-600" />
            <p className="text-sm text-gray-700">AI Notes</p>
          </div>
          <NotePanel notes="Auto-generated notes will appear here based on your learning progress." />
        </div>
      </div>

      <section className="space-y-4">
        <div className="flex items-center gap-2">
          <ListVideo size={18} className="text-gray-700" />
          <h2 className="text-xl font-semibold text-gray-900">Recommended Next</h2>
        </div>
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <VideoGrid
            videos={
              recData?.recommendations?.slice(0, 3).map((rec) => ({
                video_id: rec.video.id,
                title: rec.video.title,
                category: rec.reason,
                duration: rec.video.duration || 0,
                thumbnail_url: rec.video.thumbnail_url,
                youtube_id: rec.video.youtube_id,
                youtube_url: rec.video.youtube_url,
                video_url: rec.video.video_url,
                source: rec.video.source,
              })) ||
              mockVideos.slice(0, 3).map((item) => ({
                video_id: item.id,
                title: item.title,
                category: item.topic,
                duration: item.duration,
                thumbnail_url: item.thumbnailUrl,
                youtube_id: item.youtubeId,
                youtube_url: item.youtubeId ? `https://www.youtube.com/watch?v=${item.youtubeId}` : undefined,
                video_url: item.youtubeId ? `https://www.youtube.com/watch?v=${item.youtubeId}` : undefined,
                source: 'youtube',
              }))
            }
          />
          <div className="mt-6 text-right">
            <span className="inline-flex items-center gap-2 text-sm text-gray-700">
              View more recommendations <ChevronRight size={16} />
            </span>
          </div>
        </div>
      </section>

      <QuizModal videoId={video.id} />
    </div>
  )
}

export default WatchPage
