import api from './api';

export interface SignupData {
  email: string;
  password: string;
  full_name?: string;
  interests?: string[];
  goals?: string;
  preferred_duration?: string;
}

export interface LoginData {
  email: string;
  password: string;
}

export interface UserProfile {
  user_id: string;
  email: string;
  full_name?: string;
  interests: string[];
  goals?: string[];
  skill_level: string;
  preferred_duration?: string;
  total_watch_time: number;
  videos_completed: number;
  created_at: string;
  updated_at: string;
}

export interface UserProfileUpdate {
  full_name?: string;
  interests?: string[];
  goals?: string[];
  skill_level?: string;
  preferred_duration?: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user_id: string;
}

class AuthService {
  // Signup
  async signup(data: SignupData): Promise<AuthResponse> {
    const response = await api.post<AuthResponse>('/auth/signup', data);
    if (response.data.access_token) {
      localStorage.setItem('access_token', response.data.access_token);
      localStorage.setItem('user_id', response.data.user_id);
    }
    return response.data;
  }

  // Login
  async login(data: LoginData): Promise<AuthResponse> {
    const response = await api.post<AuthResponse>('/auth/login', data);
    if (response.data.access_token) {
      localStorage.setItem('access_token', response.data.access_token);
      localStorage.setItem('user_id', response.data.user_id);
    }
    return response.data;
  }

  // Logout
  logout(): void {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_id');
    window.location.href = '/login';
  }

  // Get current user profile
  async getCurrentUser(): Promise<UserProfile> {
    const response = await api.get<UserProfile>('/auth/me');
    return response.data;
  }

  // Update current user profile
  async updateProfile(data: UserProfileUpdate): Promise<UserProfile> {
    const response = await api.patch<UserProfile>('/auth/profile', data);
    return response.data;
  }

  // Check if user is authenticated
  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token');
  }

  // Get auth token
  getToken(): string | null {
    return localStorage.getItem('access_token');
  }

  // Get user ID
  getUserId(): string | null {
    return localStorage.getItem('user_id');
  }
}

const authService = new AuthService();
export { authService, AuthService };
export default authService;