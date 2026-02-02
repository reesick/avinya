import { Analytics } from '../types'

export const mockAnalytics: Analytics = {
  timeSpentPerTopic: [
    { topic: 'React', hours: 12.5 },
    { topic: 'TypeScript', hours: 8.2 },
    { topic: 'JavaScript', hours: 6.7 },
    { topic: 'CSS', hours: 4.3 },
  ],
  quizScoreTrend: [
    { date: '2026-01-25', score: 65 },
    { date: '2026-01-26', score: 70 },
    { date: '2026-01-27', score: 75 },
    { date: '2026-01-29', score: 80 },
    { date: '2026-01-30', score: 85 },
    { date: '2026-02-01', score: 90 },
  ],
  learningStreak: 7,
  totalHoursLearned: 31.7,
  averageQuizScore: 77.5,
  completedVideos: 4,
  totalVideos: 8,
}
