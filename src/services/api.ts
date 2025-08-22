import axios, { AxiosInstance, AxiosResponse, AxiosError, AxiosRequestConfig } from 'axios';
import config from '../config/environment';
import { 
  ApiError, 
  LoginCredentials, 
  RegisterData, 
  User, 
  RefreshTokenResponse,
  LoginResponse,
  UploadResponse,
  FileUploadProgress,
  DashboardMetrics,
  AnalysisResult,
  ImportBatch,
  ReportHistory,
  ImportMapping,
  StandardRate,
  StandardRateCreate,
  StandardRateUpdate
} from '../types';

/**
 * Enhanced API Client with comprehensive features:
 * - Automatic token management and refresh
 * - Request/response interceptors
 * - Error handling and retry logic
 * - Upload progress tracking
 * - Request cancellation
 */

// Create axios instance with base configuration
const apiClient: AxiosInstance = axios.create({
  baseURL: config.api.baseUrl,
  timeout: config.api.timeout,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Token management utilities
const tokenManager = {
  getToken: (): string | null => localStorage.getItem(config.auth.tokenKey),
  setToken: (token: string): void => localStorage.setItem(config.auth.tokenKey, token),
  removeToken: (): void => localStorage.removeItem(config.auth.tokenKey),
  
  getRefreshToken: (): string | null => localStorage.getItem(config.auth.refreshTokenKey),
  setRefreshToken: (token: string): void => localStorage.setItem(config.auth.refreshTokenKey, token),
  removeRefreshToken: (): void => localStorage.removeItem(config.auth.refreshTokenKey),
  
  clearAll: (): void => {
    tokenManager.removeToken();
    tokenManager.removeRefreshToken();
  },
};

// Track ongoing refresh request to prevent multiple simultaneous refreshes
let isRefreshing = false;
let failedQueue: Array<{
  resolve: (value: any) => void;
  reject: (reason: any) => void;
}> = [];

const processQueue = (error: any, token: string | null = null) => {
  failedQueue.forEach(({ resolve, reject }) => {
    if (error) {
      reject(error);
    } else {
      resolve(token);
    }
  });
  
  failedQueue = [];
};

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = tokenManager.getToken();
    console.log(`📤 API Request: ${config.method?.toUpperCase()} ${config.url}`, {
      hasToken: !!token,
      tokenPreview: token ? `${token.substring(0, 20)}...` : 'none'
    });
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling and token refresh
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    console.log(`📥 API Response: ${response.status} ${response.config.method?.toUpperCase()} ${response.config.url}`);
    return response;
  },
  async (error: AxiosError) => {
    console.log(`❌ API Error: ${error.response?.status} ${error.config?.method?.toUpperCase()} ${error.config?.url}`, error.response?.data);
    const originalRequest = error.config as AxiosRequestConfig & { _retry?: boolean };

    if (error.response?.status === 401 && !originalRequest._retry) {
      console.log('🔄 401 error detected, attempting token refresh...');
      
      if (isRefreshing) {
        console.log('⏳ Token refresh already in progress, queueing request...');
        // If refresh is already in progress, queue this request
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        }).then((token) => {
          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${token}`;
          }
          return apiClient(originalRequest);
        });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      try {
        const refreshToken = tokenManager.getRefreshToken();
        if (!refreshToken) {
          console.error('❌ No refresh token available');
          throw new Error('No refresh token available');
        }

        console.log('🔄 Refreshing token with refresh token...');
        const response = await axios.post(`${config.api.baseUrl}/auth/refresh`, {
          refresh_token: refreshToken,
        });

        const { access_token, refresh_token: newRefreshToken } = response.data;
        console.log('✅ Token refresh successful');
        
        tokenManager.setToken(access_token);
        if (newRefreshToken) {
          tokenManager.setRefreshToken(newRefreshToken);
        }

        processQueue(null, access_token);
        
        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
        }
        
        return apiClient(originalRequest);
      } catch (refreshError) {
        console.error('❌ Token refresh failed:', refreshError);
        processQueue(refreshError, null);
        tokenManager.clearAll();
        
        // Redirect to login page
        console.log('🔄 Redirecting to login page...');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    // Handle other errors
    const apiError: ApiError = {
      message: (error.response?.data as any)?.message || error.message || 'An error occurred',
      status: error.response?.status || 500,
      code: (error.response?.data as any)?.code || 'UNKNOWN_ERROR',
      details: (error.response?.data as any)?.details,
    };

    return Promise.reject(apiError);
  }
);

// Authentication API
export const authAPI = {
  login: async (credentials: LoginCredentials): Promise<LoginResponse> => {
    // Use real login endpoint
    const response = await apiClient.post('/auth/login', credentials);
    const { access_token, refresh_token, user } = response.data;
    
    // Store tokens
    tokenManager.setToken(access_token);
    tokenManager.setRefreshToken(refresh_token);
    
    // Return combined response matching LoginResponse interface
    return {
      access_token,
      refresh_token,
      user
    };
  },
  
  register: async (userData: RegisterData): Promise<User> => {
    const response = await apiClient.post('/api/auth/register', userData);
    return response.data;
  },
  
  logout: async (): Promise<void> => {
    try {
      await apiClient.post('/api/auth/logout');
    } finally {
      tokenManager.clearAll();
    }
  },
  
  refresh: async (): Promise<RefreshTokenResponse> => {
    const refreshToken = tokenManager.getRefreshToken();
    if (!refreshToken) {
      throw new Error('No refresh token available');
    }
    
    const response = await apiClient.post('/api/auth/refresh', {
      refresh_token: refreshToken,
    });
    
    const { access_token, refresh_token: newRefreshToken } = response.data;
    tokenManager.setToken(access_token);
    if (newRefreshToken) {
      tokenManager.setRefreshToken(newRefreshToken);
    }
    
    return response.data;
  },
  
  getCurrentUser: async (): Promise<User> => {
    const response = await apiClient.get('/auth/me');
    return response.data;
  },
  
  forgotPassword: async (email: string): Promise<{ message: string }> => {
    const response = await apiClient.post('/api/auth/forgot-password', { email });
    return response.data;
  },
  
  resetPassword: async (token: string, password: string): Promise<{ message: string }> => {
    const response = await apiClient.post('/api/auth/reset-password', { token, password });
    return response.data;
  },
};

// Dashboard API
export const dashboardAPI = {
  getMetrics: async (): Promise<DashboardMetrics> => {
    const response = await apiClient.get('/dashboard/metrics-test');
    return response.data;
  },
  
  getRecentActivity: async (): Promise<any[]> => {
    const response = await apiClient.get('/dashboard/activity');
    return response.data;
  },
};

// Import API with file upload progress tracking
export const importAPI = {
  uploadFile: async (
    file: File,
    type: 'provider' | 'techtool',
    provider?: 'MTN' | 'Vodacom',
    onProgress?: (progress: FileUploadProgress) => void
  ): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('type', type);
    if (provider) {
      formData.append('provider', provider);
    }
    
    const response = await apiClient.post('/api/import/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const progress: FileUploadProgress = {
            loaded: progressEvent.loaded,
            total: progressEvent.total,
            percentage: Math.round((progressEvent.loaded * 100) / progressEvent.total),
          };
          onProgress(progress);
        }
      },
    });
    
    return response.data;
  },
  
  validateMapping: async (batchId: string, mapping: ImportMapping): Promise<{ isValid: boolean; errors?: string[] }> => {
    const response = await apiClient.post(`/api/import/${batchId}/validate`, mapping);
    return response.data;
  },
  
  confirmImport: async (batchId: string, mapping: ImportMapping): Promise<{ message: string }> => {
    const response = await apiClient.post(`/api/import/${batchId}/confirm`, mapping);
    return response.data;
  },
  
  getBatches: async (limit?: number, offset?: number): Promise<ImportBatch[]> => {
    const response = await apiClient.get('/api/import/batches', {
      params: { limit, offset },
    });
    return response.data;
  },
  
  getBatch: async (batchId: string): Promise<ImportBatch> => {
    const response = await apiClient.get(`/api/import/batches/${batchId}`);
    return response.data;
  },
  
  deleteBatch: async (batchId: string): Promise<{ message: string }> => {
    const response = await apiClient.delete(`/api/import/batches/${batchId}`);
    return response.data;
  },
};

// Analysis API
export const analysisAPI = {
  runAnalysis: async (): Promise<{ message: string; taskId: string }> => {
    const response = await apiClient.post('/api/analysis/run');
    return response.data;
  },
  
  getResults: async (
    type?: string,
    provider?: string,
    dateFrom?: string,
    dateTo?: string,
    limit?: number,
    offset?: number
  ): Promise<AnalysisResult[]> => {
    const response = await apiClient.get('/api/analysis/results', {
      params: { type, provider, date_from: dateFrom, date_to: dateTo, limit, offset },
    });
    return response.data;
  },
  
  getResultById: async (resultId: string): Promise<AnalysisResult> => {
    const response = await apiClient.get(`/api/analysis/results/${resultId}`);
    return response.data;
  },
  
  exportResults: async (
    format: 'excel' | 'csv',
    filters?: {
      type?: string;
      provider?: string;
      dateFrom?: string;
      dateTo?: string;
    }
  ): Promise<{ downloadUrl: string }> => {
    const response = await apiClient.post('/api/analysis/export', {
      format,
      filters,
    });
    return response.data;
  },
};

// Reports API
export const reportsAPI = {
  generateReport: async (
    type: 'monthly' | 'custom',
    format: 'excel' | 'csv',
    filters?: any
  ): Promise<{ message: string; reportId: string }> => {
    const response = await apiClient.post('/api/reports/generate', {
      type,
      format,
      filters,
    });
    return response.data;
  },
  
  getReports: async (limit?: number, offset?: number): Promise<ReportHistory[]> => {
    const response = await apiClient.get('/api/reports', {
      params: { limit, offset },
    });
    return response.data;
  },
  
  getReport: async (reportId: string): Promise<ReportHistory> => {
    const response = await apiClient.get(`/api/reports/${reportId}`);
    return response.data;
  },
  
  downloadReport: async (reportId: string): Promise<Blob> => {
    const response = await apiClient.get(`/api/reports/download/${reportId}`, {
      responseType: 'blob',
    });
    return response.data;
  },
  
  deleteReport: async (reportId: string): Promise<{ message: string }> => {
    const response = await apiClient.delete(`/api/reports/${reportId}`);
    return response.data;
  },
};

// Admin API
export const adminAPI = {
  getUsers: async (limit?: number, offset?: number): Promise<User[]> => {
    const response = await apiClient.get('/api/admin/users', {
      params: { limit, offset },
    });
    return response.data;
  },
  
  createUser: async (userData: RegisterData): Promise<User> => {
    const response = await apiClient.post('/api/admin/users', userData);
    return response.data;
  },
  
  updateUser: async (userId: string, userData: Partial<User>): Promise<User> => {
    const response = await apiClient.put(`/api/admin/users/${userId}`, userData);
    return response.data;
  },
  
  deleteUser: async (userId: string): Promise<{ message: string }> => {
    const response = await apiClient.delete(`/api/admin/users/${userId}`);
    return response.data;
  },
  
  getSystemHealth: async (): Promise<{ status: string; details: any }> => {
    const response = await apiClient.get('/api/admin/health');
    return response.data;
  },
  
  getSystemLogs: async (level?: string, limit?: number): Promise<any[]> => {
    const response = await apiClient.get('/api/admin/logs', {
      params: { level, limit },
    });
    return response.data;
  },
};

// Standard Rates API
export const standardRatesAPI = {
  getRates: async (): Promise<StandardRate[]> => {
    const response = await apiClient.get('/admin/standard-rates');
    return response.data;
  },
  
  createRate: async (rateData: StandardRateCreate): Promise<StandardRate> => {
    const response = await apiClient.post('/admin/standard-rates', rateData);
    return response.data;
  },
  
  updateRate: async (rateId: string, rateData: StandardRateUpdate): Promise<StandardRate> => {
    const response = await apiClient.put(`/admin/standard-rates/${rateId}`, rateData);
    return response.data;
  },
  
  deleteRate: async (rateId: string): Promise<{ message: string }> => {
    const response = await apiClient.delete(`/admin/standard-rates/${rateId}`);
    return response.data;
  },
  
  getRateByProvider: async (provider: string): Promise<StandardRate> => {
    const response = await apiClient.get(`/admin/standard-rates/${provider}`);
    return response.data;
  },
};

// Utility functions
export const createCancelToken = () => axios.CancelToken.source();

export const isApiError = (error: any): error is ApiError => {
  return error && typeof error.message === 'string' && typeof error.status === 'number';
};

export const downloadFile = (blob: Blob, filename: string) => {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
};

// Export token manager for use in auth context
export { tokenManager };

// Export main API client
export default apiClient;
