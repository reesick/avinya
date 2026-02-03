export const extractYouTubeId = (value?: string | null): string | undefined => {
  if (!value) return undefined

  const trimmed = value.trim()
  if (!trimmed) return undefined

  if (/^[a-zA-Z0-9_-]{6,}$/.test(trimmed) && !trimmed.includes('http')) {
    return trimmed
  }

  const patterns = [
    /youtube\.com\/watch\?v=([a-zA-Z0-9_-]{6,})/i,
    /youtu\.be\/([a-zA-Z0-9_-]{6,})/i,
    /youtube\.com\/embed\/([a-zA-Z0-9_-]{6,})/i,
  ]

  for (const pattern of patterns) {
    const match = trimmed.match(pattern)
    if (match?.[1]) return match[1]
  }

  return undefined
}

export const getYouTubeThumbnail = (youtubeId?: string): string | undefined => {
  if (!youtubeId) return undefined
  return `https://img.youtube.com/vi/${youtubeId}/maxresdefault.jpg`
}

export const resolveYouTubeId = (...candidates: Array<string | undefined | null>): string | undefined => {
  for (const candidate of candidates) {
    const id = extractYouTubeId(candidate)
    if (id) return id
  }
  return undefined
}
