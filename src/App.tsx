import { Provider } from 'react-redux';
import { Navigate, Route, BrowserRouter as Router, Routes } from 'react-router-dom';
import ProtectedRoute from './components/auth/ProtectedRoute';
import { AuthProvider } from './contexts/AuthContext';
import { ThemeProvider } from './contexts/ThemeContext';
import { ChartModeProvider } from './contexts/ChartModeContext';
import { store } from './store';

// Auth pages
import LoginPage from './pages/auth/LoginPage';
import UnauthorizedPage from './pages/auth/UnauthorizedPage';

// Main application pages  
import DashboardPage from './pages/dashboard/DashboardPage';
import AnalysisPage from './pages/analysis/AnalysisPage';
import AnalyticsPage from './pages/analytics/AnalyticsPage';
import ImportWizardPage from './pages/import/ImportWizardPage';
import ReportsPage from './pages/reports/ReportsPage';
import SettingsPage from './pages/settings/SettingsPage';
import AdminPage from './pages/admin/AdminPage';

// Layout components
import MainLayout from './components/layout/MainLayout';

// Global styles
import './index.css';

function App() {
  return (
    <Provider store={store}>
      <Router>
        <ThemeProvider>
          <ChartModeProvider>
            <AuthProvider>
              <div className="min-h-screen transition-colors duration-300">
              <Routes>
                {/* Public auth routes */}
                <Route path="/login" element={<LoginPage />} />
                <Route path="/unauthorized" element={<UnauthorizedPage />} />

                {/* Protected routes with main layout */}
                <Route 
                  path="/" 
                  element={
                    <ProtectedRoute>
                      <MainLayout />
                    </ProtectedRoute>
                  }
                >
                  <Route index element={<Navigate to="/dashboard" replace />} />
                  <Route path="dashboard" element={<DashboardPage />} />
                  <Route path="analysis" element={<AnalysisPage />} />
                  <Route path="analytics" element={<AnalyticsPage />} />
                  <Route path="import" element={<ImportWizardPage />} />
                  <Route path="reports" element={<ReportsPage />} />
                  <Route path="settings" element={<SettingsPage />} />
                  
                  {/* Admin-only routes */}
                  <Route 
                    path="admin/*" 
                    element={
                      <ProtectedRoute requiredRole="Admin">
                        <AdminPage />
                      </ProtectedRoute>
                    } 
                  />
                </Route>

                {/* Catch all route */}
                <Route path="*" element={<Navigate to="/dashboard" replace />} />
              </Routes>
              </div>
            </AuthProvider>
          </ChartModeProvider>
        </ThemeProvider>
      </Router>
    </Provider>
  );
}

export default App;