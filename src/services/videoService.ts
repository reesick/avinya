import api from './api';

export interface VideoUploadData {
  title: string;
  description?: string;
  category: string;
  tags: string[];
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  videoFile: File;
  thumbnailFile?: File;
}

export interface Video {
  id: string;
  title: string;
  description?: string;
  category: string;
  tags: string[];
  duration: number;
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  creator?: string;
  video_url?: string;
  youtube_id?: string;
  youtube_url?: string;
  topic?: string;
  source?: 'local' | 'youtube';
  thumbnail_url?: string;
  views: number;
  avg_completion_rate: number;
  avg_quiz_score: number;
  upload_date: string;
  created_at: string;
  updated_at: string;
}

class VideoService {
  // Upload video
  async uploadVideo(data: VideoUploadData): Promise<Video> {
    const formData = new FormData();
    
    // Add metadata
    formData.append('title', data.title);
    if (data.description) formData.append('description', data.description);
    formData.append('category', data.category);
    formData.append('tags', JSON.stringify(data.tags));
    formData.append('difficulty', data.difficulty);
    
    // Add files
    formData.append('video_file', data.videoFile);
    if (data.thumbnailFile) {
      formData.append('thumbnail_file', data.thumbnailFile);
    }
    
    const response = await api.post<Video>('/videos/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  }

  // Get all videos
  async getVideos(params?: {
    category?: string;
    difficulty?: string;
    tags?: string[];
    limit?: number;
    offset?: number;
  }): Promise<Video[]> {
    const response = await api.get<Video[]>('/videos', { params });
    return response.data;
  }

  // Get video by ID
  async getVideoById(id: string): Promise<Video> {
    const response = await api.get<Video>(`/videos/${id}`);
    return response.data;
  }

  // Search videos
  async searchVideos(query: string, limit: number = 10): Promise<Video[]> {
    const response = await api.get<Video[]>(`/videos/search/${query}`, {
      params: { limit }
    });
    return response.data;
  }

  // Update video
  async updateVideo(id: string, data: Partial<VideoUploadData>): Promise<Video> {
    const response = await api.put<Video>(`/videos/${id}`, data);
    return response.data;
  }

  // Delete video
  async deleteVideo(id: string): Promise<void> {
    await api.delete(`/videos/${id}`);
  }
}

const videoService = new VideoService();
export { videoService, VideoService };
export default videoService;