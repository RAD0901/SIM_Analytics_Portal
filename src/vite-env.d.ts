/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string
  readonly VITE_API_TIMEOUT: string
  readonly VITE_TOKEN_STORAGE_KEY: string
  readonly VITE_REFRESH_TOKEN_STORAGE_KEY: string
  readonly VITE_ENABLE_ANALYTICS: string
  readonly VITE_ENABLE_REPORTS: string
  readonly VITE_ENABLE_ADMIN: string
  readonly VITE_ENABLE_REALTIME_UPDATES: string
  readonly VITE_AUTO_REFRESH_INTERVAL: string
  readonly VITE_MAX_FILE_SIZE: string
  readonly VITE_ALLOWED_FILE_TYPES: string
  readonly VITE_CHUNK_SIZE: string
  readonly VITE_DEFAULT_PROVIDER: string
  readonly VITE_ENABLE_PROVIDER_THEMES: string
  readonly VITE_DASHBOARD_REFRESH_INTERVAL: string
  readonly VITE_CHART_ANIMATION_DURATION: string
  readonly VITE_LOG_LEVEL: string
  readonly VITE_ENABLE_DEV_TOOLS: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
