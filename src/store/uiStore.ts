import { create } from 'zustand'

interface UIState {
  isSidebarOpen: boolean
  isChatOpen: boolean
  quizModalOpen: boolean
  toggleSidebar: () => void
  openChat: () => void
  closeChat: () => void
  openQuiz: () => void
  closeQuiz: () => void
}

export const useUIStore = create<UIState>((set) => ({
  isSidebarOpen: true,
  isChatOpen: false,
  quizModalOpen: false,
  toggleSidebar: () => set((state) => ({ isSidebarOpen: !state.isSidebarOpen })),
  openChat: () => set({ isChatOpen: true }),
  closeChat: () => set({ isChatOpen: false }),
  openQuiz: () => set({ quizModalOpen: true }),
  closeQuiz: () => set({ quizModalOpen: false }),
}))
