import api from './api'

export interface InteractionPayload {
  video_id: string
  interaction_type: 'view' | 'like' | 'dislike' | 'bookmark' | 'complete'
}

export interface WatchPayload {
  video_id: string
  watch_duration: number
  completion_percentage: number
}

export const interactionService = {
  async logInteraction(payload: InteractionPayload) {
    const response = await api.post('/interactions/record', payload)
    return response.data
  },

  async logWatch(payload: WatchPayload) {
    const response = await api.post('/interactions/watch', payload)
    return response.data
  },

  async logSkills(skills: string[]) {
    const response = await api.post('/interactions/skills', { skills })
    return response.data
  },
}