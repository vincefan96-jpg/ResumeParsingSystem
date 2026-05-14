const API_BASE_URL = 'http://localhost:8000/api';

interface ApiResponse<T> {
  data: T;
  status: number;
}

export interface User {
  id: string;
  email: string;
  name: string;
  role: string;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface Resume {
  id: string;
  filename: string;
  status: string;
  parsed_data: ParsedData | null;
  created_at: string;
}

export interface ParsedData {
  name: string | null;
  email: string | null;
  phone: string | null;
  education: Array<{ school: string; degree: string }>;
  skills: string[];
  experience: Array<{ company: string; start_date: string; end_date: string }>;
}

export interface Position {
  id: string;
  title: string;
  company: string | null;
  description: string | null;
  requirements: {
    skills?: string[];
    experience?: string;
    education?: string;
  } | null;
  created_at: string;
}

export interface BatchUploadResult {
  filename: string;
  success: boolean;
  message: string;
  resume_id?: string;
}

export interface BatchUploadResponse {
  total_count: number;
  success_count: number;
  failed_count: number;
  results: BatchUploadResult[];
}

export interface Suggestion {
  type: string;
  title: string;
  content: string;
  priority: string;
}

export interface MatchResult {
  id: string;
  resume_id: string;
  position_id: string;
  score: number;
  details: {
    skill_match: number;
    experience_match: number;
    education_match: number;
    missing_skills: string[];
    matched_skills: string[];
  };
  suggestions: Suggestion[];
  created_at: string;
}

export interface DeleteMatchResponse {
  message: string;
  success: boolean;
}

export interface DeleteAllMatchResponse {
  message: string;
  deleted_count: number;
}

class ApiService {
  private token: string | null = null;

  constructor() {
    const savedToken = localStorage.getItem('access_token');
    if (savedToken) {
      this.token = savedToken;
    }
  }

  setToken(token: string) {
    this.token = token;
    localStorage.setItem('access_token', token);
  }

  getToken() {
    return this.token;
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem('access_token');
  }

  private async request<T>(
    url: string,
    method: string = 'GET',
    body?: unknown,
    isFormData: boolean = false
  ): Promise<ApiResponse<T>> {
    const requestHeaders: Record<string, string> = {};
    
    if (!isFormData) {
      requestHeaders['Content-Type'] = 'application/json';
    }

    if (this.token) {
      requestHeaders['Authorization'] = `Bearer ${this.token}`;
    }

    const options: RequestInit = {
      method,
      headers: requestHeaders,
    };

    if (body && method !== 'GET') {
      options.body = isFormData ? (body as FormData) : JSON.stringify(body);
    }

    const response = await fetch(`${API_BASE_URL}${url}`, options);
    
    let data: unknown;
    if (response.status === 204) {
      data = null;
    } else {
      data = await response.json();
    }

    return {
      data: data as T,
      status: response.status,
    };
  }

  async register(email: string, password: string, name?: string): Promise<ApiResponse<User>> {
    return this.request<User>('/auth/register', 'POST', { email, password, name });
  }

  async login(email: string, password: string): Promise<ApiResponse<TokenResponse>> {
    return this.request<TokenResponse>('/auth/login', 'POST', { email, password });
  }

  async getMe(): Promise<ApiResponse<User>> {
    return this.request<User>('/auth/me');
  }

  async uploadResume(file: File): Promise<ApiResponse<Resume>> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/resumes`, {
      method: 'POST',
      headers: {
        Authorization: this.token ? `Bearer ${this.token}` : '',
      },
      body: formData,
    });

    const data = await response.json();

    return {
      data,
      status: response.status,
    };
  }

  async getResumes(): Promise<ApiResponse<Resume[]>> {
    return this.request<Resume[]>('/resumes');
  }

  async getResume(id: string): Promise<ApiResponse<Resume>> {
    return this.request<Resume>(`/resumes/${id}`);
  }

  async deleteResume(id: string): Promise<ApiResponse<void>> {
    return this.request<void>(`/resumes/${id}`, 'DELETE');
  }

  async uploadResumes(files: File[]): Promise<ApiResponse<BatchUploadResponse>> {
    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });
    return this.request<BatchUploadResponse>('/resumes/batch', 'POST', formData, true);
  }

  async createPosition(position: Omit<Position, 'id' | 'created_at'>): Promise<ApiResponse<Position>> {
    return this.request<Position>('/positions', 'POST', position);
  }

  async getPositions(): Promise<ApiResponse<Position[]>> {
    return this.request<Position[]>('/positions');
  }

  async getPosition(id: string): Promise<ApiResponse<Position>> {
    return this.request<Position>(`/positions/${id}`);
  }

  async updatePosition(id: string, position: Partial<Position>): Promise<ApiResponse<Position>> {
    return this.request<Position>(`/positions/${id}`, 'PUT', position);
  }

  async deletePosition(id: string): Promise<ApiResponse<void>> {
    return this.request<void>(`/positions/${id}`, 'DELETE');
  }

  async matchResume(resumeId: string, positionId: string): Promise<ApiResponse<MatchResult>> {
    return this.request<MatchResult>('/match', 'POST', { resume_id: resumeId, position_id: positionId });
  }

  async getMatchResults(resumeId: string): Promise<ApiResponse<MatchResult[]>> {
    return this.request<MatchResult[]>(`/match/${resumeId}/positions`);
  }

  async getMatchHistory(): Promise<ApiResponse<MatchResult[]>> {
    return this.request<MatchResult[]>('/match/history');
  }

  async deleteMatchResult(matchId: string): Promise<ApiResponse<DeleteMatchResponse>> {
    return this.request<DeleteMatchResponse>(`/match/${matchId}`, 'DELETE');
  }

  async deleteAllMatchResultsForResume(resumeId: string): Promise<ApiResponse<DeleteAllMatchResponse>> {
    return this.request<DeleteAllMatchResponse>(`/match/resume/${resumeId}/all`, 'DELETE');
  }

  async getTodayResumesCount(): Promise<ApiResponse<{ count: number }>> {
    return this.request<{ count: number }>('/resumes/today/count');
  }

  async searchResumes(keyword: string): Promise<ApiResponse<Resume[]>> {
    return this.request<Resume[]>(`/resumes/search?keyword=${encodeURIComponent(keyword)}`);
  }

  async searchPositions(keyword: string): Promise<ApiResponse<Position[]>> {
    return this.request<Position[]>(`/positions/search?keyword=${encodeURIComponent(keyword)}`);
  }
}

export const api = new ApiService();