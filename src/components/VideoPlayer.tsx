interface VideoPlayerProps {
  youtubeId?: string
  videoUrl?: string
  title: string
  source?: 'youtube' | 'local'
  className?: string
}

const VideoPlayer = ({ 
  youtubeId, 
  videoUrl, 
  title, 
  source = 'youtube',
  className = '' 
}: VideoPlayerProps) => {
  return (
    <div className={`relative w-full ${className}`}>
      <div className="aspect-video w-full">
        {source === 'youtube' && youtubeId ? (
          <iframe
            src={`https://www.youtube.com/embed/${youtubeId}`}
            title={title}
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowFullScreen
            className="w-full h-full rounded-lg"
          />
        ) : videoUrl ? (
          <video
            src={videoUrl}
            title={title}
            controls
            className="w-full h-full rounded-lg bg-black"
          />
        ) : (
          <div className="w-full h-full bg-gray-300 rounded-lg flex items-center justify-center">
            <span className="text-gray-600">Video not available</span>
          </div>
        )}
      </div>
    </div>
  )
}

export default VideoPlayer
