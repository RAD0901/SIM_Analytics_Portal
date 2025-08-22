import React from 'react';
import { Outlet } from 'react-router-dom';
import { Provider } from 'react-redux';
import { store } from '../../store';
import { AuthProvider } from '../../contexts/AuthContext';
import { ThemeProvider } from '../../contexts/ThemeContext';
import { useAuth } from '../../contexts/AuthContext';

const AppLayoutContent: React.FC = () => {
  const { isAuthenticated } = useAuth();

  return (
    <>
      {/* Navigation component will be added when available */}
      <main className={isAuthenticated ? 'pt-16' : ''}>
        <Outlet />
      </main>
    </>
  );
};

const AppLayout: React.FC = () => {
  return (
    <Provider store={store}>
      <ThemeProvider>
        <AuthProvider>
          <AppLayoutContent />
        </AuthProvider>
      </ThemeProvider>
    </Provider>
  );
};

export default AppLayout;
