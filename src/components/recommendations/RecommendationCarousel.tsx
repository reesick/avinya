import { useRecommendations } from '../../hooks/useRecommendations'
import VideoCard from '../video/VideoCard'

interface RecommendationCarouselProps {
  userId: string
}

const RecommendationCarousel = ({ userId }: RecommendationCarouselProps) => {
  const { data, isLoading } = useRecommendations(userId)

  if (isLoading) {
    return <div className="text-sm text-gray-500">Loading recommendations...</div>
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {data?.recommendations.map((rec) => (
        <VideoCard
          key={rec.video.id}
          videoId={rec.video.id}
          title={rec.video.title}
          category={rec.reason}
          duration={rec.video.duration || 900}
          thumbnailUrl={rec.video.thumbnail_url}
          youtubeId={rec.video.youtube_id}
          videoUrl={rec.video.video_url || rec.video.youtube_url}
          source={rec.video.source}
        />
      ))}
    </div>
  )
}

export default RecommendationCarousel
