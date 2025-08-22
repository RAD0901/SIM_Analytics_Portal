/**
 * Environment Configuration
 * Centralized configuration management for the SIM Analytics Platform
 */

export interface ProviderTheme {
  name: string;
  primary: string;
  secondary: string;
  accent: string;
  background: string;
  foreground: string;
  logo?: string;
}

export const PROVIDER_THEMES: Record<string, ProviderTheme> = {
  mtn: {
    name: 'MTN',
    primary: '#FFCB05', // MTN Yellow
    secondary: '#000000',
    accent: '#FFE55C',
    background: '#FFFFFF',
    foreground: '#000000',
  },
  vodacom: {
    name: 'Vodacom',
    primary: '#E60000', // Vodacom Red
    secondary: '#FFFFFF',
    accent: '#FF4444',
    background: '#FFFFFF',
    foreground: '#000000',
  },
  airtel: {
    name: 'Airtel',
    primary: '#ED1C24', // Airtel Red
    secondary: '#000000',
    accent: '#FF5A5A',
    background: '#FFFFFF',
    foreground: '#000000',
  },
  telkom: {
    name: 'Telkom',
    primary: '#0085CA', // Telkom Blue
    secondary: '#FFFFFF',
    accent: '#40A2D8',
    background: '#FFFFFF',
    foreground: '#000000',
  },
  vodafone: {
    name: 'Vodafone',
    primary: '#E60000', // Vodafone Red
    secondary: '#FFFFFF',
    accent: '#FF4444',
    background: '#FFFFFF',
    foreground: '#000000',
  },
  linksfield: {
    name: 'Linksfield',
    primary: '#00A651', // Green
    secondary: '#FFFFFF',
    accent: '#33B86C',
    background: '#FFFFFF',
    foreground: '#000000',
  },
  cellc: {
    name: 'Cell C',
    primary: '#8E44AD', // Purple
    secondary: '#FFFFFF',
    accent: '#A569BD',
    background: '#FFFFFF',
    foreground: '#000000',
  },
  default: {
    name: 'Default',
    primary: '#3B82F6', // Blue
    secondary: '#1F2937',
    accent: '#60A5FA',
    background: '#FFFFFF',
    foreground: '#111827',
  },
};

export const config = {
  // API Configuration
  api: {
    baseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
    timeout: parseInt(import.meta.env.VITE_API_TIMEOUT || '30000'),
  },

  // Authentication
  auth: {
    tokenKey: import.meta.env.VITE_TOKEN_STORAGE_KEY || 'sim_analytics_token',
    refreshTokenKey: import.meta.env.VITE_REFRESH_TOKEN_STORAGE_KEY || 'sim_analytics_refresh_token',
  },

  // Feature Flags
  features: {
    analytics: import.meta.env.VITE_ENABLE_ANALYTICS === 'true',
    reports: import.meta.env.VITE_ENABLE_REPORTS === 'true',
    admin: import.meta.env.VITE_ENABLE_ADMIN === 'true',
    realtimeUpdates: import.meta.env.VITE_ENABLE_REALTIME_UPDATES === 'true',
    autoRefreshInterval: parseInt(import.meta.env.VITE_AUTO_REFRESH_INTERVAL || '30000'),
  },

  // File Upload
  upload: {
    maxFileSize: parseInt(import.meta.env.VITE_MAX_FILE_SIZE || '104857600'), // 100MB
    allowedFileTypes: import.meta.env.VITE_ALLOWED_FILE_TYPES?.split(',') || ['.xlsx', '.xls', '.csv'],
    chunkSize: parseInt(import.meta.env.VITE_CHUNK_SIZE || '1048576'), // 1MB
  },

  // Provider Themes
  theme: {
    defaultProvider: import.meta.env.VITE_DEFAULT_PROVIDER || 'mtn',
    enableProviderThemes: import.meta.env.VITE_ENABLE_PROVIDER_THEMES === 'true',
    themes: PROVIDER_THEMES,
  },

  // Dashboard
  dashboard: {
    refreshInterval: parseInt(import.meta.env.VITE_DASHBOARD_REFRESH_INTERVAL || '60000'),
    chartAnimationDuration: parseInt(import.meta.env.VITE_CHART_ANIMATION_DURATION || '750'),
  },

  // Development
  dev: {
    logLevel: import.meta.env.VITE_LOG_LEVEL || 'info',
    enableDevTools: import.meta.env.VITE_ENABLE_DEV_TOOLS === 'true',
  },
} as const;

export default config;
