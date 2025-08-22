import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { ReportHistory } from '../../types';
import { reportsAPI } from '../../services/api';

interface ReportsState {
  history: ReportHistory[];
  currentReport: ReportHistory | null;
  isGenerating: boolean;
  error: string | null;
}

export const generateReport = createAsyncThunk(
  'reports/generate',
  async (params: {
    type: 'monthly' | 'custom';
    format: 'excel' | 'csv';
    filters?: any;
  }, { rejectWithValue }) => {
    try {
      const response = await reportsAPI.generateReport(params.type, params.format, params.filters);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to generate report');
    }
  }
);

export const fetchReportsHistory = createAsyncThunk(
  'reports/fetchHistory',
  async (params: { limit?: number; offset?: number } = {}, { rejectWithValue }) => {
    try {
      const response = await reportsAPI.getReports(params.limit, params.offset);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to fetch reports history');
    }
  }
);

export const getReportById = createAsyncThunk(
  'reports/getById',
  async (reportId: string, { rejectWithValue }) => {
    try {
      const response = await reportsAPI.getReport(reportId);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to get report');
    }
  }
);

export const downloadReport = createAsyncThunk(
  'reports/download',
  async (reportId: string, { rejectWithValue }) => {
    try {
      await reportsAPI.downloadReport(reportId);
      return reportId;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to download report');
    }
  }
);

export const deleteReport = createAsyncThunk(
  'reports/delete',
  async (reportId: string, { rejectWithValue }) => {
    try {
      await reportsAPI.deleteReport(reportId);
      return reportId;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to delete report');
    }
  }
);

const initialState: ReportsState = {
  history: [],
  currentReport: null,
  isGenerating: false,
  error: null,
};

const reportsSlice = createSlice({
  name: 'reports',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    clearCurrentReport: (state) => {
      state.currentReport = null;
    },
    updateReportStatus: (state, action) => {
      const { reportId, status, downloadUrl } = action.payload;
      const report = state.history.find(r => r.id === reportId);
      if (report) {
        report.status = status;
        if (downloadUrl) {
          report.downloadUrl = downloadUrl;
        }
      }
      if (state.currentReport && state.currentReport.id === reportId) {
        state.currentReport.status = status;
        if (downloadUrl) {
          state.currentReport.downloadUrl = downloadUrl;
        }
      }
    },
  },
  extraReducers: (builder) => {
    builder
      // Generate report
      .addCase(generateReport.pending, (state) => {
        state.isGenerating = true;
        state.error = null;
      })
      .addCase(generateReport.fulfilled, (state, action) => {
        state.isGenerating = false;
        // The API returns { message, reportId }, so we need to create a placeholder report
        const expirationDate = new Date();
        expirationDate.setDate(expirationDate.getDate() + 7); // 7 days from now
        const newReport: ReportHistory = {
          id: action.payload.reportId,
          name: `Report ${new Date().toLocaleDateString()}`,
          type: 'excel', // Default, will be updated when fetched
          status: 'generating',
          generatedBy: 'current-user', // Will be updated from API
          createdAt: new Date().toISOString(),
          expiresAt: expirationDate.toISOString(),
        };
        state.currentReport = newReport;
        state.history.unshift(newReport);
      })
      .addCase(generateReport.rejected, (state, action) => {
        state.isGenerating = false;
        state.error = action.payload as string;
      })
      // Fetch history
      .addCase(fetchReportsHistory.fulfilled, (state, action) => {
        state.history = action.payload;
      })
      .addCase(fetchReportsHistory.rejected, (state, action) => {
        state.error = action.payload as string;
      })
      // Get by ID
      .addCase(getReportById.fulfilled, (state, action) => {
        const report = action.payload;
        const existingIndex = state.history.findIndex(r => r.id === report.id);
        if (existingIndex >= 0) {
          state.history[existingIndex] = report;
        }
        if (state.currentReport?.id === report.id) {
          state.currentReport = report;
        }
      })
      .addCase(getReportById.rejected, (state, action) => {
        state.error = action.payload as string;
      })
      // Download report
      .addCase(downloadReport.rejected, (state, action) => {
        state.error = action.payload as string;
      })
      // Delete report
      .addCase(deleteReport.fulfilled, (state, action) => {
        state.history = state.history.filter(r => r.id !== action.payload);
        if (state.currentReport?.id === action.payload) {
          state.currentReport = null;
        }
      })
      .addCase(deleteReport.rejected, (state, action) => {
        state.error = action.payload as string;
      });
  },
});

export const { clearError, clearCurrentReport, updateReportStatus } = reportsSlice.actions;
export default reportsSlice.reducer;
