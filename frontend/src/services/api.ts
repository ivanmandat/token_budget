import axios from 'axios';

// API через nginx proxy (/tb-api/ -> localhost:8000/api/)
const API_BASE_URL = import.meta.env.VITE_API_URL || '/tb-api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Получить токен авторизации из localStorage
 * OpenWebUI хранит токен в localStorage.token
 */
function getAuthToken(): string | null {
  try {
    return localStorage.getItem('token');
  } catch (e) {
    console.error('Error getting token from localStorage:', e);
    return null;
  }
}

/**
 * Interceptor для добавления токена в каждый запрос
 */
api.interceptors.request.use(
  (config) => {
    const token = getAuthToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

/**
 * Interceptor для обработки ошибок авторизации
 */
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      console.error('Authentication failed. Please log in to OpenWebUI.');
      // Можно перенаправить на страницу логина OpenWebUI
      // window.location.href = '/auth';
    }
    return Promise.reject(error);
  }
);

export interface User {
  id: string;
  email: string;
  name: string;
  role: string;  // "admin" | "user"
  profile_image_url?: string;
}

export interface UserStats {
  user_id: string;
  email?: string;
  name?: string;
  monthly_budget: number;  // USD
  current_month_spent: number;  // USD
  reset_date: string;
  usage_percentage: number;
}

export interface UpdateLimitRequest {
  monthly_budget: number;  // USD
}

export interface ConfigResponse {
  default_monthly_budget: number;  // USD
}

export interface UpdateConfigRequest {
  default_monthly_budget: number;  // USD
}

export interface UsageStat {
  date: string;
  total_cost: number;  // USD
  total_tokens?: number;  // Optional for backwards compatibility
  model_name?: string;
}

export interface ModelStat {
  model_name: string;
  request_count: number;
  total_tokens: number;
  total_cost: number;
}

export interface UserStatsResponse {
  user_id: string;
  period_days: number;
  daily_stats: UsageStat[];
  model_stats: ModelStat[];  // Добавлено!
  summary: {
    current_month: {
      total_cost?: number;
      total_tokens?: number;
      request_count: number;
      models_count: number;
    };
    last_30_days: {
      total_cost?: number;
      total_tokens?: number;
      request_count: number;
    };
  };
}

export interface ModelPricing {
  id: number;
  model_pattern: string;
  input_price_per_1m: number;  // USD per 1M tokens
  output_price_per_1m: number;  // USD per 1M tokens
  priority: number;
  is_active: boolean;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface CreateModelPricingRequest {
  model_pattern: string;
  input_price_per_1m: number;
  output_price_per_1m: number;
  priority?: number;
  description?: string | null;
}

export interface UpdateModelPricingRequest {
  input_price_per_1m?: number;
  output_price_per_1m?: number;
  priority?: number;
  is_active?: boolean;
  description?: string | null;
}

export const apiService = {
  // Auth
  async getCurrentUser(): Promise<User> {
    // Используем OpenWebUI API напрямую для получения текущего пользователя
    const token = getAuthToken();
    if (!token) {
      throw new Error('No authentication token found');
    }
    
    const response = await axios.get<User>('/api/v1/auths/me', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });
    return response.data;
  },

  // Users
  async getUsers(): Promise<UserStats[]> {
    const response = await api.get<UserStats[]>('users');
    return response.data;
  },

  async getUserLimit(userId: string): Promise<UserStats> {
    const response = await api.get<UserStats>(`/api/users/${userId}/limit`);
    return response.data;
  },

  async updateUserLimit(userId: string, budget: number): Promise<void> {
    await api.put(`/users/${userId}/limit`, { monthly_budget: budget });
  },

  async getUserStats(userId: string, days: number = 30): Promise<UserStatsResponse> {
    const response = await api.get<UserStatsResponse>(`/users/${userId}/stats`, {
      params: { days },
    });
    return response.data;
  },

  // Config
  async getConfig(): Promise<ConfigResponse> {
    const response = await api.get<ConfigResponse>('config');
    return response.data;
  },

  async updateConfig(defaultBudget: number): Promise<void> {
    await api.put('config', { default_monthly_budget: defaultBudget });
  },

  // Sync
  async syncUsers(): Promise<void> {
    await api.post('sync');
  },

  // Model Pricing
  async getModelPricing(): Promise<ModelPricing[]> {
    const response = await api.get<ModelPricing[]>('model-pricing/');
    return response.data;
  },

  async createModelPricing(data: CreateModelPricingRequest): Promise<ModelPricing> {
    const response = await api.post<ModelPricing>('model-pricing/', data);
    return response.data;
  },

  async updateModelPricing(id: number, data: UpdateModelPricingRequest): Promise<ModelPricing> {
    const response = await api.put<ModelPricing>(`/api/model-pricing/${id}/`, data);
    return response.data;
  },

  async deleteModelPricing(id: number): Promise<void> {
    await api.delete(`/model-pricing/${id}/`);
  },
};

