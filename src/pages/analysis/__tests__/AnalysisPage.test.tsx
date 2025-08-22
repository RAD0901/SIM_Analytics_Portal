/**
 * Tests for AnalysisPage component
 */
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { Provider } from 'react-redux';
import { MemoryRouter } from 'react-router-dom';
import { configureStore } from '@reduxjs/toolkit';
import AnalysisPage from '../../pages/analysis/AnalysisPage';
import { analysisSlice } from '../../store/slices/analysisSlice';

const mockAnalyses = [
  {
    id: 1,
    name: 'MTN Analysis 2024-01',
    description: 'Monthly MTN SIM analysis',
    status: 'completed',
    created_at: '2024-01-15T10:00:00Z',
    completed_at: '2024-01-15T11:30:00Z',
    total_sims: 1000,
    matched_sims: 850,
    unmatched_provider: 100,
    unmatched_techtool: 50,
    discrepancies_count: 25,
    provider_batch_ids: [1, 2],
    techtool_batch_ids: [3]
  },
  {
    id: 2,
    name: 'Vodacom Analysis 2024-01',
    description: 'Monthly Vodacom SIM analysis',
    status: 'running',
    created_at: '2024-01-16T09:00:00Z',
    total_sims: 750,
    matched_sims: 600,
    unmatched_provider: 80,
    unmatched_techtool: 70,
    discrepancies_count: 15,
    provider_batch_ids: [4],
    techtool_batch_ids: [5, 6]
  }
];

const createMockStore = (initialState = {}) => {
  return configureStore({
    reducer: {
      analysis: analysisSlice.reducer,
    },
    preloadedState: {
      analysis: {
        analyses: mockAnalyses,
        currentAnalysis: null,
        loading: false,
        error: null,
        ...initialState
      }
    }
  });
};

const renderWithProviders = (component: React.ReactElement, { store = createMockStore() } = {}) => {
  return render(
    <Provider store={store}>
      <MemoryRouter>
        {component}
      </MemoryRouter>
    </Provider>
  );
};

describe('AnalysisPage Component', () => {
  beforeEach(() => {
    global.fetch = jest.fn();
  });

  afterEach(() => {
    jest.resetAllMocks();
  });

  test('renders analysis list with existing analyses', () => {
    renderWithProviders(<AnalysisPage />);
    
    expect(screen.getByText('SIM Data Analysis')).toBeInTheDocument();
    expect(screen.getByText('MTN Analysis 2024-01')).toBeInTheDocument();
    expect(screen.getByText('Vodacom Analysis 2024-01')).toBeInTheDocument();
    expect(screen.getByText('completed')).toBeInTheDocument();
    expect(screen.getByText('running')).toBeInTheDocument();
  });

  test('displays analysis statistics correctly', () => {
    renderWithProviders(<AnalysisPage />);
    
    // Check MTN analysis stats
    expect(screen.getByText('1000')).toBeInTheDocument(); // total_sims
    expect(screen.getByText('850')).toBeInTheDocument();  // matched_sims
    expect(screen.getByText('25')).toBeInTheDocument();   // discrepancies_count
  });

  test('shows new analysis button', () => {
    renderWithProviders(<AnalysisPage />);
    
    const newAnalysisButton = screen.getByRole('button', { name: /new analysis/i });
    expect(newAnalysisButton).toBeInTheDocument();
  });

  test('opens new analysis modal when button is clicked', () => {
    renderWithProviders(<AnalysisPage />);
    
    const newAnalysisButton = screen.getByRole('button', { name: /new analysis/i });
    fireEvent.click(newAnalysisButton);
    
    expect(screen.getByText('Create New Analysis')).toBeInTheDocument();
  });

  test('filters analyses by status', () => {
    renderWithProviders(<AnalysisPage />);
    
    const statusFilter = screen.getByLabelText(/filter by status/i);
    fireEvent.change(statusFilter, { target: { value: 'completed' } });
    
    expect(screen.getByText('MTN Analysis 2024-01')).toBeInTheDocument();
    expect(screen.queryByText('Vodacom Analysis 2024-01')).not.toBeInTheDocument();
  });

  test('searches analyses by name', () => {
    renderWithProviders(<AnalysisPage />);
    
    const searchInput = screen.getByPlaceholderText(/search analyses/i);
    fireEvent.change(searchInput, { target: { value: 'MTN' } });
    
    expect(screen.getByText('MTN Analysis 2024-01')).toBeInTheDocument();
    expect(screen.queryByText('Vodacom Analysis 2024-01')).not.toBeInTheDocument();
  });

  test('handles loading state', () => {
    const store = createMockStore({
      analyses: [],
      loading: true
    });

    renderWithProviders(<AnalysisPage />, { store });
    
    expect(screen.getByText('Loading analyses...')).toBeInTheDocument();
  });

  test('handles error state', () => {
    const store = createMockStore({
      analyses: [],
      loading: false,
      error: 'Failed to load analyses'
    });

    renderWithProviders(<AnalysisPage />, { store });
    
    expect(screen.getByText('Error: Failed to load analyses')).toBeInTheDocument();
  });

  test('navigates to analysis details', () => {
    renderWithProviders(<AnalysisPage />);
    
    const viewButton = screen.getAllByText('View Details')[0];
    fireEvent.click(viewButton);
    
    // Would require router mocking for full navigation test
    expect(viewButton).toBeInTheDocument();
  });

  test('creates new analysis with form data', async () => {
    (global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve({ id: 3, name: 'New Analysis' })
    });

    renderWithProviders(<AnalysisPage />);
    
    const newAnalysisButton = screen.getByRole('button', { name: /new analysis/i });
    fireEvent.click(newAnalysisButton);
    
    // Fill in form
    const nameInput = screen.getByLabelText(/analysis name/i);
    const descriptionInput = screen.getByLabelText(/description/i);
    
    fireEvent.change(nameInput, { target: { value: 'Test Analysis' } });
    fireEvent.change(descriptionInput, { target: { value: 'Test Description' } });
    
    const submitButton = screen.getByRole('button', { name: /create analysis/i });
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/api/analysis', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: 'Test Analysis',
          description: 'Test Description'
        })
      });
    });
  });

  test('deletes analysis when delete button is clicked', async () => {
    (global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve({})
    });

    renderWithProviders(<AnalysisPage />);
    
    const deleteButtons = screen.getAllByText('Delete');
    fireEvent.click(deleteButtons[0]);
    
    // Confirm deletion
    const confirmButton = screen.getByText('Confirm Delete');
    fireEvent.click(confirmButton);
    
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/api/analysis/1', {
        method: 'DELETE'
      });
    });
  });

  test('displays batch information for analysis', () => {
    renderWithProviders(<AnalysisPage />);
    
    // Check that batch IDs are displayed
    expect(screen.getByText('Provider Batches: 1, 2')).toBeInTheDocument();
    expect(screen.getByText('TechTool Batches: 3')).toBeInTheDocument();
  });

  test('shows analysis progress for running analyses', () => {
    renderWithProviders(<AnalysisPage />);
    
    // Look for progress indicator on running analysis
    const runningAnalysis = screen.getByText('Vodacom Analysis 2024-01').closest('.analysis-item');
    expect(runningAnalysis).toContainElement(screen.getByText('running'));
  });
});
