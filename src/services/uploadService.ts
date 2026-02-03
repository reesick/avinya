export const uploadService = {
  async uploadVideo(payload: {
    title: string
    description: string
    category: string
    difficulty: string
    tags: string[]
  }) {
    return {
      video_id: `vid-${Date.now()}`,
      title: payload.title,
      description: payload.description,
      category: payload.category,
      difficulty: payload.difficulty,
      video_url: 'https://example.com/video.mp4',
      thumbnail_url: 'https://placehold.co/640x360',
      upload_date: new Date().toISOString(),
    }
  },
}
