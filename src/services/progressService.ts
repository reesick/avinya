import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

export interface ProgressOverview {
  total_watch_time_hours: number
  completed_videos: number
  total_videos: number
  completion_percentage: number
  average_quiz_score: number
  total_quizzes_taken: number
  current_streak_days: number
  skills_count: number
  skills: Array<{
    skill_name: string
    proficiency_level: number
  }>
}

export interface TopicTime {
  topic: string
  hours: number
  percentage: number
}

export interface QuizTrend {
  date: string
  score: number
  topic: string
  difficulty: string
}

export interface RecentActivity {
  type: 'video_watch' | 'quiz_completed'
  title: string
  category?: string
  completion?: number
  score?: number
  difficulty?: string
  timestamp: string
}

export interface SkillProgress {
  skill: string
  proficiency: number
  last_updated: string
}

class ProgressService {
  private getAuthHeader() {
    const token = localStorage.getItem('access_token')
    return { Authorization: `Bearer ${token}` }
  }

  async getProgressOverview(): Promise<ProgressOverview> {
    const response = await axios.get(`${API_BASE_URL}/progress/overview`, {
      headers: this.getAuthHeader(),
    })
    return response.data
  }

  async getTimeByTopic(): Promise<TopicTime[]> {
    const response = await axios.get(`${API_BASE_URL}/progress/time-by-topic`, {
      headers: this.getAuthHeader(),
    })
    return response.data
  }

  async getQuizTrend(limit: number = 10): Promise<QuizTrend[]> {
    const response = await axios.get(`${API_BASE_URL}/progress/quiz-trend?limit=${limit}`, {
      headers: this.getAuthHeader(),
    })
    return response.data
  }

  async getRecentActivity(limit: number = 20): Promise<RecentActivity[]> {
    const response = await axios.get(`${API_BASE_URL}/progress/recent-activity?limit=${limit}`, {
      headers: this.getAuthHeader(),
    })
    return response.data
  }

  async getSkillProgress(): Promise<SkillProgress[]> {
    const response = await axios.get(`${API_BASE_URL}/progress/skill-progress`, {
      headers: this.getAuthHeader(),
    })
    return response.data
  }
}

export const progressService = new ProgressService()
