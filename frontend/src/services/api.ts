import axios from 'axios';

// Используем относительный путь для работы через Vite proxy
const API_BASE_URL = import.meta.env.VITE_API_URL || '';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface UserStats {
  user_id: string;
  email?: string;
  name?: string;
  monthly_limit: number;
  current_month_tokens: number;
  reset_date: string;
  usage_percentage: number;
}

export interface UpdateLimitRequest {
  monthly_limit: number;
}

export interface ConfigResponse {
  default_monthly_limit: number;
}

export interface UpdateConfigRequest {
  default_monthly_limit: number;
}

export interface UsageStat {
  date: string;
  total_tokens: number;
  model_name?: string;
}

export interface UserStatsResponse {
  user_id: string;
  period_days: number;
  daily_stats: UsageStat[];
  summary: {
    current_month: {
      total_tokens: number;
      request_count: number;
      models_count: number;
    };
    last_30_days: {
      total_tokens: number;
      request_count: number;
    };
  };
}

export const apiService = {
  // Users
  async getUsers(): Promise<UserStats[]> {
    const response = await api.get<UserStats[]>('/api/users');
    return response.data;
  },

  async getUserLimit(userId: string): Promise<UserStats> {
    const response = await api.get<UserStats>(`/api/users/${userId}/limit`);
    return response.data;
  },

  async updateUserLimit(userId: string, limit: number): Promise<void> {
    await api.put(`/api/users/${userId}/limit`, { monthly_limit: limit });
  },

  async getUserStats(userId: string, days: number = 30): Promise<UserStatsResponse> {
    const response = await api.get<UserStatsResponse>(`/api/users/${userId}/stats`, {
      params: { days },
    });
    return response.data;
  },

  // Config
  async getConfig(): Promise<ConfigResponse> {
    const response = await api.get<ConfigResponse>('/api/config');
    return response.data;
  },

  async updateConfig(defaultLimit: number): Promise<void> {
    await api.put('/api/config', { default_monthly_limit: defaultLimit });
  },

  // Sync
  async syncUsers(): Promise<void> {
    await api.post('/api/sync');
  },
};

