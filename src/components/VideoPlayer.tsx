interface VideoPlayerProps {
  youtubeId: string
  title: string
  className?: string
}

const VideoPlayer = ({ youtubeId, title, className = '' }: VideoPlayerProps) => {
  return (
    <div className={`relative w-full ${className}`}>
      <div className="aspect-video w-full">
        <iframe
          src={`https://www.youtube.com/embed/${youtubeId}`}
          title={title}
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
          allowFullScreen
          className="w-full h-full rounded-lg"
        />
      </div>
    </div>
  )
}

export default VideoPlayer
