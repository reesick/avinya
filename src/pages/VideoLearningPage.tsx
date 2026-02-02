import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useLearning } from '../contexts/LearningContext'
import { api } from '../api/mockApi'
import { Video } from '../types'
import Card from '../components/Card'
import Button from '../components/Button'
import VideoPlayer from '../components/VideoPlayer'
import Tag from '../components/Tag'
import { ThumbsUp, ThumbsDown, HelpCircle, FileText, CheckCircle } from 'lucide-react'

const VideoLearningPage = () => {
  const { videoId } = useParams<{ videoId: string }>()
  const navigate = useNavigate()
  const { completeLesson, setCurrentVideo } = useLearning()
  const [video, setVideo] = useState<Video | null>(null)
  const [loading, setLoading] = useState(true)
  const [understanding, setUnderstanding] = useState<'understood' | 'somewhat' | 'need-help' | null>(null)

  useEffect(() => {
    const loadVideo = async () => {
      if (!videoId) return
      
      try {
        const response = await api.getVideoById(videoId)
        setVideo(response.data)
        setCurrentVideo(response.data)
      } catch (error) {
        console.error('Failed to load video:', error)
      } finally {
        setLoading(false)
      }
    }

    loadVideo()
  }, [videoId, setCurrentVideo])

  const handleUnderstanding = (level: 'understood' | 'somewhat' | 'need-help') => {
    setUnderstanding(level)
    if (videoId) {
      completeLesson(videoId, level)
    }
  }

  const handleTakeQuiz = () => {
    navigate(`/quiz/${videoId}`)
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  if (!video) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600">Video not found</p>
        <Button onClick={() => navigate('/dashboard')} className="mt-4">
          Back to Dashboard
        </Button>
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Video Player */}
      <Card className="p-6">
        <VideoPlayer youtubeId={video.youtubeId} title={video.title} />
      </Card>

      {/* Video Info */}
      <Card className="p-6">
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1">
            <h1 className="text-2xl font-bold text-gray-900 mb-2">{video.title}</h1>
            <div className="flex items-center gap-2 mb-3">
              <Tag variant="primary">{video.topic}</Tag>
              <Tag>{video.difficulty}</Tag>
              <Tag variant="default">
                {Math.round(video.duration / 60)} min
              </Tag>
            </div>
            <p className="text-gray-600">{video.description}</p>
          </div>
        </div>

        {/* Self Assessment */}
        <div className="border-t border-gray-200 pt-6 mt-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            How well did you understand this lesson?
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button
              onClick={() => handleUnderstanding('understood')}
              className={`p-4 rounded-lg border-2 transition-all ${
                understanding === 'understood'
                  ? 'border-green-500 bg-green-50'
                  : 'border-gray-200 hover:border-green-300'
              }`}
            >
              <ThumbsUp className={`w-6 h-6 mx-auto mb-2 ${
                understanding === 'understood' ? 'text-green-600' : 'text-gray-400'
              }`} />
              <p className="font-medium text-gray-900">Understood</p>
              <p className="text-sm text-gray-600">I got it!</p>
            </button>

            <button
              onClick={() => handleUnderstanding('somewhat')}
              className={`p-4 rounded-lg border-2 transition-all ${
                understanding === 'somewhat'
                  ? 'border-yellow-500 bg-yellow-50'
                  : 'border-gray-200 hover:border-yellow-300'
              }`}
            >
              <ThumbsDown className={`w-6 h-6 mx-auto mb-2 ${
                understanding === 'somewhat' ? 'text-yellow-600' : 'text-gray-400'
              }`} />
              <p className="font-medium text-gray-900">Somewhat Clear</p>
              <p className="text-sm text-gray-600">Need more practice</p>
            </button>

            <button
              onClick={() => handleUnderstanding('need-help')}
              className={`p-4 rounded-lg border-2 transition-all ${
                understanding === 'need-help'
                  ? 'border-red-500 bg-red-50'
                  : 'border-gray-200 hover:border-red-300'
              }`}
            >
              <HelpCircle className={`w-6 h-6 mx-auto mb-2 ${
                understanding === 'need-help' ? 'text-red-600' : 'text-gray-400'
              }`} />
              <p className="font-medium text-gray-900">Need Help</p>
              <p className="text-sm text-gray-600">Let's review</p>
            </button>
          </div>
        </div>

        {understanding && (
          <div className="mt-6">
            <Button
              onClick={handleTakeQuiz}
              size="lg"
              fullWidth
              className="flex items-center justify-center gap-2"
            >
              <CheckCircle className="w-5 h-5" />
              Take Quiz to Test Your Knowledge
            </Button>
          </div>
        )}
      </Card>

      {/* Notes Section */}
      {video.notes && (
        <Card className="p-6">
          <div className="flex items-center gap-2 mb-4">
            <FileText className="w-5 h-5 text-primary-600" />
            <h3 className="text-lg font-semibold text-gray-900">Lesson Notes</h3>
          </div>
          <div className="prose prose-sm max-w-none">
            <p className="text-gray-700 whitespace-pre-wrap">{video.notes}</p>
          </div>
        </Card>
      )}
    </div>
  )
}

export default VideoLearningPage
