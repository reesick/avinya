import VideoCard from './VideoCard'

interface VideoGridProps {
  videos: {
    video_id: string
    title: string
    category: string
    duration: number
    thumbnail_url?: string
    youtube_id?: string
    youtube_url?: string
    video_url?: string
    source?: string
  }[]
}

const VideoGrid = ({ videos }: VideoGridProps) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {videos.map((video) => (
        <VideoCard
          key={video.video_id}
          videoId={video.video_id}
          title={video.title}
          category={video.category}
          duration={video.duration}
          thumbnailUrl={video.thumbnail_url}
          youtubeId={video.youtube_id}
          videoUrl={video.video_url || video.youtube_url}
          source={video.source}
        />
      ))}
    </div>
  )
}

export default VideoGrid
