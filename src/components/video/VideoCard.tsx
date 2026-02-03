import { Play } from 'lucide-react'
import { Link } from 'react-router-dom'
import { getYouTubeThumbnail, resolveYouTubeId } from '../../utils/video'

interface VideoCardProps {
  videoId: string
  title: string
  category: string
  duration: number
  thumbnailUrl?: string
  youtubeId?: string
  videoUrl?: string
  source?: string
}

const VideoCard = ({ videoId, title, category, duration, thumbnailUrl, youtubeId, videoUrl }: VideoCardProps) => {
  const resolvedYouTubeId = resolveYouTubeId(youtubeId, videoUrl)
  const resolvedThumbnail = thumbnailUrl || getYouTubeThumbnail(resolvedYouTubeId)

  return (
    <Link to={`/watch/${videoId}`} className="group">
      <div className="bg-slate-800/70 rounded-xl border border-slate-700/60 overflow-hidden hover:shadow-lg hover:shadow-purple-500/20 transition">
        <div className="relative aspect-video bg-slate-900/60">
          {resolvedThumbnail ? (
            <img src={resolvedThumbnail} alt={title} className="w-full h-full object-cover" />
          ) : (
            <div className="w-full h-full flex items-center justify-center">
              <Play className="w-10 h-10 text-slate-400" />
            </div>
          )}
        </div>
        <div className="p-4">
          <p className="text-xs text-cyan-300 font-semibold mb-1">{category}</p>
          <h3 className="font-semibold text-white line-clamp-2 mb-2">{title}</h3>
          <p className="text-xs text-slate-400">{Math.round(duration / 60)} min</p>
        </div>
      </div>
    </Link>
  )
}

export default VideoCard
