import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { DashboardMetrics } from '../../types';
import { dashboardAPI } from '../../services/api';

interface DashboardState {
  metrics: DashboardMetrics | null;
  recentActivity: any[];
  isLoading: boolean;
  isLoadingActivity: boolean;
  error: string | null;
}

export const fetchDashboardMetrics = createAsyncThunk(
  'dashboard/fetchMetrics',
  async (_, { rejectWithValue }) => {
    try {
      const response = await dashboardAPI.getMetrics();
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to fetch dashboard metrics');
    }
  }
);

export const fetchRecentActivity = createAsyncThunk(
  'dashboard/fetchActivity',
  async (_, { rejectWithValue }) => {
    try {
      const response = await dashboardAPI.getRecentActivity();
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to fetch recent activity');
    }
  }
);

const initialState: DashboardState = {
  metrics: null,
  recentActivity: [],
  isLoading: false,
  isLoadingActivity: false,
  error: null,
};

const dashboardSlice = createSlice({
  name: 'dashboard',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setMockData: (state, action: PayloadAction<{ metrics: DashboardMetrics; activity: any[] }>) => {
      state.metrics = action.payload.metrics;
      state.recentActivity = action.payload.activity;
      state.isLoading = false;
      state.isLoadingActivity = false;
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch metrics
      .addCase(fetchDashboardMetrics.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchDashboardMetrics.fulfilled, (state, action) => {
        state.isLoading = false;
        state.metrics = action.payload;
        state.error = null;
      })
      .addCase(fetchDashboardMetrics.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })
      // Fetch recent activity
      .addCase(fetchRecentActivity.pending, (state) => {
        state.isLoadingActivity = true;
      })
      .addCase(fetchRecentActivity.fulfilled, (state, action) => {
        state.isLoadingActivity = false;
        state.recentActivity = action.payload;
      })
      .addCase(fetchRecentActivity.rejected, (state, action) => {
        state.isLoadingActivity = false;
        state.error = action.payload as string;
      });
  },
});

export const { clearError, setMockData } = dashboardSlice.actions;
export default dashboardSlice.reducer;
