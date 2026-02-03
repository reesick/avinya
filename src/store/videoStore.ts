import { create } from 'zustand'

export interface CurrentVideo {
  id: string
  title: string
  url: string
  thumbnailUrl?: string
}

interface VideoState {
  currentVideo: CurrentVideo | null
  watchProgress: number
  setCurrentVideo: (video: CurrentVideo | null) => void
  updateProgress: (progress: number) => void
}

export const useVideoStore = create<VideoState>((set) => ({
  currentVideo: null,
  watchProgress: 0,
  setCurrentVideo: (video) => set({ currentVideo: video }),
  updateProgress: (progress) => set({ watchProgress: progress }),
}))
