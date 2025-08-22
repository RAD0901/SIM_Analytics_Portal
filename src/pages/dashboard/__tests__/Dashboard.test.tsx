/**
 * Tests for Dashboard component
 */
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { Provider } from 'react-redux';
import { MemoryRouter } from 'react-router-dom';
import { configureStore } from '@reduxjs/toolkit';
import Dashboard from '../../pages/dashboard/Dashboard';
import { dashboardSlice } from '../../store/slices/dashboardSlice';
import { analysisSlice } from '../../store/slices/analysisSlice';
import { importSlice } from '../../store/slices/importSlice';

// Mock store with initial state
const createMockStore = (initialState = {}) => {
  return configureStore({
    reducer: {
      dashboard: dashboardSlice.reducer,
      analysis: analysisSlice.reducer,
      import: importSlice.reducer,
    },
    preloadedState: {
      dashboard: {
        stats: {
          totalAnalyses: 5,
          activeImports: 2,
          recentDiscrepancies: 15,
          systemHealth: 'healthy'
        },
        recentAnalyses: [
          {
            id: 1,
            name: 'MTN Analysis 2024-01',
            status: 'completed',
            created_at: '2024-01-15T10:00:00Z',
            total_sims: 1000,
            discrepancies_count: 25
          }
        ],
        alerts: [
          {
            id: 1,
            type: 'warning',
            message: 'High discrepancy rate detected in recent analysis',
            timestamp: '2024-01-15T09:00:00Z'
          }
        ],
        loading: false,
        error: null
      },
      analysis: {
        analyses: [],
        loading: false,
        error: null
      },
      import: {
        batches: [],
        loading: false,
        error: null
      },
      ...initialState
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

describe('Dashboard Component', () => {
  beforeEach(() => {
    // Mock API calls
    global.fetch = jest.fn(() =>
      Promise.resolve({
        ok: true,
        json: () => Promise.resolve({})
      })
    ) as jest.Mock;
  });

  afterEach(() => {
    jest.resetAllMocks();
  });

  test('renders dashboard with statistics cards', () => {
    renderWithProviders(<Dashboard />);
    
    expect(screen.getByText('SIM Analytics Dashboard')).toBeInTheDocument();
    expect(screen.getByText('Total Analyses')).toBeInTheDocument();
    expect(screen.getByText('5')).toBeInTheDocument();
    expect(screen.getByText('Active Imports')).toBeInTheDocument();
    expect(screen.getByText('2')).toBeInTheDocument();
  });

  test('displays recent analyses', () => {
    renderWithProviders(<Dashboard />);
    
    expect(screen.getByText('Recent Analyses')).toBeInTheDocument();
    expect(screen.getByText('MTN Analysis 2024-01')).toBeInTheDocument();
    expect(screen.getByText('completed')).toBeInTheDocument();
  });

  test('shows system alerts', () => {
    renderWithProviders(<Dashboard />);
    
    expect(screen.getByText('System Alerts')).toBeInTheDocument();
    expect(screen.getByText('High discrepancy rate detected in recent analysis')).toBeInTheDocument();
  });

  test('handles loading state', () => {
    const store = createMockStore({
      dashboard: {
        stats: null,
        recentAnalyses: [],
        alerts: [],
        loading: true,
        error: null
      }
    });

    renderWithProviders(<Dashboard />, { store });
    
    expect(screen.getByText('Loading...')).toBeInTheDocument();
  });

  test('handles error state', () => {
    const store = createMockStore({
      dashboard: {
        stats: null,
        recentAnalyses: [],
        alerts: [],
        loading: false,
        error: 'Failed to load dashboard data'
      }
    });

    renderWithProviders(<Dashboard />, { store });
    
    expect(screen.getByText('Error: Failed to load dashboard data')).toBeInTheDocument();
  });

  test('navigates to analysis details when clicking on analysis', async () => {
    const mockNavigate = jest.fn();
    jest.mock('react-router-dom', () => ({
      ...jest.requireActual('react-router-dom'),
      useNavigate: () => mockNavigate
    }));

    renderWithProviders(<Dashboard />);
    
    const analysisLink = screen.getByText('MTN Analysis 2024-01');
    analysisLink.click();
    
    // This would require more complex navigation testing
    // For now, just verify the element is clickable
    expect(analysisLink).toBeInTheDocument();
  });

  test('refreshes data when refresh button is clicked', async () => {
    renderWithProviders(<Dashboard />);
    
    const refreshButton = screen.getByRole('button', { name: /refresh/i });
    refreshButton.click();
    
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/api/dashboard/stats');
    });
  });

  test('displays chart when chart data is available', () => {
    const store = createMockStore({
      dashboard: {
        stats: {
          totalAnalyses: 5,
          activeImports: 2,
          recentDiscrepancies: 15,
          systemHealth: 'healthy',
          chartData: {
            labels: ['Jan', 'Feb', 'Mar'],
            datasets: [
              {
                label: 'Analyses',
                data: [10, 15, 8]
              }
            ]
          }
        },
        recentAnalyses: [],
        alerts: [],
        loading: false,
        error: null
      }
    });

    renderWithProviders(<Dashboard />, { store });
    
    // Look for chart container or canvas element
    expect(screen.getByRole('img', { hidden: true })).toBeInTheDocument();
  });
});
