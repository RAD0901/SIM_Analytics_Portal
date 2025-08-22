// Redux store types based on SIM Analytics Platform requirements

// API Error types
export interface ApiError {
  message: string;
  status: number;
  code: string;
  details?: any;
}

// Authentication types
export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  name: string;
  email: string;
  password: string;
  role?: 'Admin' | 'Analyst' | 'Viewer';
}

export interface RefreshTokenResponse {
  access_token: string;
  refresh_token?: string;
}

export interface LoginResponse {
  access_token: string;
  refresh_token: string;
  user: User;
}

// File Upload types
export interface FileUploadProgress {
  loaded: number;
  total: number;
  percentage: number;
}

export interface UploadResponse {
  message: string;
  batchId: string;
  recordCount: number;
}

// Column Mapping types
export interface ColumnMapping {
  sourceColumn: string;
  targetField: string;
  required: boolean;
  dataType: 'string' | 'number' | 'date' | 'boolean';
}

export interface ImportMapping {
  fileName: string;
  columns: ColumnMapping[];
  mergeOption: 'sim-and-cell';
  provider?: 'MTN' | 'Vodacom';
}

export interface User {
  id: string;
  email: string;
  name: string;
  role: 'Admin' | 'Analyst' | 'Viewer';
  permissions: string[];
  createdAt: string;
  lastLogin?: string;
}

export interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

export interface ProviderData {
  id: string;
  simNumber: string;
  cellNumber: string;
  provider: 'MTN' | 'Vodacom';
  batchId: string;
  createdAt: string;
}

export interface TechToolData {
  id: string;
  simNumber: string;
  cellNumber: string;
  status: 'Active' | 'Provisioned' | 'Canceled' | 'Suspended';
  customer: string;
  dateAdded: string;
  dateRemoved?: string;
  batchId: string;
}

export interface AnalysisResult {
  id: string;
  type: 'cancelled-sims' | 'active-not-linked' | 'provider-only' | 'techtool-only';
  simNumber: string;
  cellNumber: string;
  provider?: 'MTN' | 'Vodacom';
  status?: string;
  customer?: string;
  dateAdded?: string;
  dateRemoved?: string;
  potentialSavings?: number;
  batchId: string;
  createdAt: string;
}

export interface ImportBatch {
  id: string;
  type: 'provider' | 'techtool';
  fileName: string;
  provider?: 'MTN' | 'Vodacom';
  recordCount: number;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  mergeOption: 'sim-and-cell';
  errorMessage?: string;
  uploadedBy: string;
  createdAt: string;
  completedAt?: string;
}

export interface DashboardMetrics {
  totalCancelledSims: number;
  totalActiveNotLinked: number;
  totalProviderOnly: number;
  totalTechToolOnly: number;
  potentialMonthlySavings: number;
  lastImportDate: string;
  monthlyTrend: {
    month: string;
    cancelledSims: number;
    savings: number;
  }[];
}

export interface ReportHistory {
  id: string;
  name: string;
  type: 'excel' | 'csv';
  status: 'generating' | 'completed' | 'failed';
  downloadUrl?: string;
  generatedBy: string;
  createdAt: string;
  expiresAt: string;
}

// Standard Rate types
export interface StandardRate {
  id: string;
  provider: string;
  monthly_rate: number;
  effective_date: string;
  notes?: string;
  updated_by: string;
  created_at: string;
  updated_at: string;
}

export interface StandardRateCreate {
  provider: string;
  monthly_rate: number;
  notes?: string;
}

export interface StandardRateUpdate {
  monthly_rate?: number;
  notes?: string;
}

export interface AppState {
  auth: AuthState;
  dashboard: {
    metrics: DashboardMetrics | null;
    isLoading: boolean;
    error: string | null;
  };
  import: {
    batches: ImportBatch[];
    currentBatch: ImportBatch | null;
    isUploading: boolean;
    uploadProgress: number;
    error: string | null;
  };
  analysis: {
    results: AnalysisResult[];
    filters: {
      type?: string;
      provider?: string;
      dateRange?: [string, string];
    };
    isLoading: boolean;
    error: string | null;
  };
  reports: {
    history: ReportHistory[];
    isGenerating: boolean;
    error: string | null;
  };
  admin: {
    users: User[];
    standardRates: StandardRate[];
    isLoading: boolean;
    error: string | null;
  };
}
