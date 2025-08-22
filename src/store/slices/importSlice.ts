import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { ImportBatch } from '../../types';
import { importAPI } from '../../services/api';

interface ImportState {
  batches: ImportBatch[];
  currentBatch: ImportBatch | null;
  isUploading: boolean;
  uploadProgress: number;
  error: string | null;
}

export const uploadProviderFile = createAsyncThunk(
  'import/uploadProvider',
  async (params: { file: File; provider?: 'MTN' | 'Vodacom' }, { rejectWithValue }) => {
    try {
      const response = await importAPI.uploadFile(params.file, 'provider', params.provider);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to upload provider file');
    }
  }
);

export const uploadTechToolFile = createAsyncThunk(
  'import/uploadTechTool',
  async (file: File, { rejectWithValue }) => {
    try {
      const response = await importAPI.uploadFile(file, 'techtool');
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to upload TechTool file');
    }
  }
);

export const confirmImport = createAsyncThunk(
  'import/confirm',
  async (params: { batchId: string; mapping: any }, { rejectWithValue }) => {
    try {
      const response = await importAPI.confirmImport(params.batchId, params.mapping);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to confirm import');
    }
  }
);

export const fetchImportBatches = createAsyncThunk(
  'import/fetchBatches',
  async (params: { limit?: number; offset?: number } = {}, { rejectWithValue }) => {
    try {
      const response = await importAPI.getBatches(params.limit, params.offset);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message || 'Failed to fetch import batches');
    }
  }
);

const initialState: ImportState = {
  batches: [],
  currentBatch: null,
  isUploading: false,
  uploadProgress: 0,
  error: null,
};

const importSlice = createSlice({
  name: 'import',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setUploadProgress: (state, action) => {
      state.uploadProgress = action.payload;
    },
    clearCurrentBatch: (state) => {
      state.currentBatch = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Upload provider file
      .addCase(uploadProviderFile.pending, (state) => {
        state.isUploading = true;
        state.error = null;
      })
      .addCase(uploadProviderFile.fulfilled, (state, action) => {
        state.isUploading = false;
        // The API returns UploadResponse, we need to create a batch object
        const newBatch: ImportBatch = {
          id: action.payload.batchId,
          type: 'provider',
          fileName: `provider-file-${Date.now()}`, // Placeholder since not in response
          provider: 'MTN', // Will be updated from actual data
          recordCount: action.payload.recordCount,
          status: 'pending',
          mergeOption: 'sim-and-cell',
          uploadedBy: 'current-user',
          createdAt: new Date().toISOString(),
        };
        state.currentBatch = newBatch;
        state.batches.unshift(newBatch);
      })
      .addCase(uploadProviderFile.rejected, (state, action) => {
        state.isUploading = false;
        state.error = action.payload as string;
      })
      // Upload TechTool file
      .addCase(uploadTechToolFile.pending, (state) => {
        state.isUploading = true;
        state.error = null;
      })
      .addCase(uploadTechToolFile.fulfilled, (state, action) => {
        state.isUploading = false;
        const newBatch: ImportBatch = {
          id: action.payload.batchId,
          type: 'techtool',
          fileName: `techtool-file-${Date.now()}`, // Placeholder since not in response
          recordCount: action.payload.recordCount,
          status: 'pending',
          mergeOption: 'sim-and-cell',
          uploadedBy: 'current-user',
          createdAt: new Date().toISOString(),
        };
        state.currentBatch = newBatch;
        state.batches.unshift(newBatch);
      })
      .addCase(uploadTechToolFile.rejected, (state, action) => {
        state.isUploading = false;
        state.error = action.payload as string;
      })
      // Confirm import
      .addCase(confirmImport.pending, (state) => {
        state.isUploading = true;
        state.error = null;
      })
      .addCase(confirmImport.fulfilled, (state) => {
        state.isUploading = false;
      })
      .addCase(confirmImport.rejected, (state, action) => {
        state.isUploading = false;
        state.error = action.payload as string;
      })
      // Fetch batches
      .addCase(fetchImportBatches.fulfilled, (state, action) => {
        state.batches = action.payload;
      });
  },
});

export const { clearError, setUploadProgress, clearCurrentBatch } = importSlice.actions;
export default importSlice.reducer;
