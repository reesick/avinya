export type Json =
  | string
  | number
  | boolean
  | null
  | { [key: string]: Json | undefined }
  | Json[]

export interface Database {
  public: {
    Tables: {
      videos: {
        Row: {
          id: string
          title: string
          description: string | null
          creator: string | null
          category: string
          tags: string[]
          duration: number
          difficulty: 'beginner' | 'intermediate' | 'advanced'
          upload_date: string
          video_url: string
          thumbnail_url: string | null
          views: number
          avg_completion_rate: number
          avg_quiz_score: number
          created_at: string
          updated_at: string
        }
        Insert: {
          id?: string
          title: string
          description?: string | null
          creator?: string | null
          category: string
          tags?: string[]
          duration: number
          difficulty: 'beginner' | 'intermediate' | 'advanced'
          upload_date?: string
          video_url: string
          thumbnail_url?: string | null
          views?: number
          avg_completion_rate?: number
          avg_quiz_score?: number
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          title?: string
          description?: string | null
          creator?: string | null
          category?: string
          tags?: string[]
          duration?: number
          difficulty?: 'beginner' | 'intermediate' | 'advanced'
          upload_date?: string
          video_url?: string
          thumbnail_url?: string | null
          views?: number
          avg_completion_rate?: number
          avg_quiz_score?: number
          created_at?: string
          updated_at?: string
        }
      }
      user_profiles: {
        Row: {
          id: string
          user_id: string
          full_name: string | null
          interests: string[]
          goals: string | null
          skill_level: Json
          preferred_duration: string | null
          total_watch_time: number
          videos_completed: number
          created_at: string
          updated_at: string
        }
        Insert: {
          id?: string
          user_id: string
          full_name?: string | null
          interests?: string[]
          goals?: string | null
          skill_level?: Json
          preferred_duration?: string | null
          total_watch_time?: number
          videos_completed?: number
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          user_id?: string
          full_name?: string | null
          interests?: string[]
          goals?: string | null
          skill_level?: Json
          preferred_duration?: string | null
          total_watch_time?: number
          videos_completed?: number
          created_at?: string
          updated_at?: string
        }
      }
      user_video_interactions: {
        Row: {
          id: string
          user_id: string
          video_id: string
          watch_duration: number
          completion_percentage: number
          quiz_score: number | null
          engagement_score: number
          liked: boolean
          watched_at: string
          updated_at: string
        }
        Insert: {
          id?: string
          user_id: string
          video_id: string
          watch_duration: number
          completion_percentage: number
          quiz_score?: number | null
          engagement_score?: number
          liked?: boolean
          watched_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          user_id?: string
          video_id?: string
          watch_duration?: number
          completion_percentage?: number
          quiz_score?: number | null
          engagement_score?: number
          liked?: boolean
          watched_at?: string
          updated_at?: string
        }
      }
    }
    Views: {
      [_ in never]: never
    }
    Functions: {
      [_ in never]: never
    }
    Enums: {
      [_ in never]: never
    }
  }
}