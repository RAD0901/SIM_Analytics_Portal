import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { AnalysisResult } from '../../types';
import { analysisAPI } from '../../services/api';

interface AnalysisFilters {
  type?: string;
  provider?: string;
  dateFrom?: string;
  dateTo?: string;
  limit?: number;
  offset?: number;
}

interface AnalysisState {
  results: AnalysisResult[];
  currentAnalysis: AnalysisResult | null;
  filters: AnalysisFilters;
  isLoading: boolean;
  isRunningAnalysis: boolean;
  error: string | null;
}

export const runAnalysis = createAsyncThunk(
  'analysis/run',
  async (_, { rejectWithValue }) => {
    try {
      const response = await analysisAPI.runAnalysis();
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to run analysis');
    }
  }
);

export const fetchAnalysisResults = createAsyncThunk(
  'analysis/fetchResults',
  async (filters: AnalysisFilters = {}, { rejectWithValue }) => {
    try {
      const response = await analysisAPI.getResults(
        filters.type,
        filters.provider,
        filters.dateFrom,
        filters.dateTo,
        filters.limit,
        filters.offset
      );
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to fetch analysis results');
    }
  }
);

export const fetchAnalysisById = createAsyncThunk(
  'analysis/fetchById',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await analysisAPI.getResultById(id);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to fetch analysis');
    }
  }
);

const initialState: AnalysisState = {
  results: [],
  currentAnalysis: null,
  filters: {},
  isLoading: false,
  isRunningAnalysis: false,
  error: null,
};

const analysisSlice = createSlice({
  name: 'analysis',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setFilters: (state, action) => {
      state.filters = action.payload;
    },
    clearCurrentAnalysis: (state) => {
      state.currentAnalysis = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Run analysis
      .addCase(runAnalysis.pending, (state) => {
        state.isRunningAnalysis = true;
        state.error = null;
      })
      .addCase(runAnalysis.fulfilled, (state) => {
        state.isRunningAnalysis = false;
        // Analysis is started, results will be fetched separately
      })
      .addCase(runAnalysis.rejected, (state, action) => {
        state.isRunningAnalysis = false;
        state.error = action.payload as string;
      })
      // Fetch results
      .addCase(fetchAnalysisResults.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchAnalysisResults.fulfilled, (state, action) => {
        state.isLoading = false;
        state.results = action.payload;
      })
      .addCase(fetchAnalysisResults.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })
      // Fetch by ID
      .addCase(fetchAnalysisById.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchAnalysisById.fulfilled, (state, action) => {
        state.isLoading = false;
        state.currentAnalysis = action.payload;
      })
      .addCase(fetchAnalysisById.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });
  },
});

export const { clearError, setFilters, clearCurrentAnalysis } = analysisSlice.actions;
export default analysisSlice.reducer;
