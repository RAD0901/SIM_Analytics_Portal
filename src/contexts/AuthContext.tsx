import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';
import { User, LoginCredentials, RegisterData } from '../types';
import { authAPI, tokenManager, isApiError } from '../services/api';
import config from '../config/environment';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (userData: RegisterData) => Promise<void>;
  logout: () => Promise<void>;
  clearError: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: React.ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const isAuthenticated = !!user && !!tokenManager.getToken();

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  const logout = useCallback(async () => {
    try {
      setIsLoading(true);
      console.log('🚪 Logout initiated...');
      await authAPI.logout();
    } catch (error) {
      // Don't show logout errors to user
      console.error('Logout error:', error);
    } finally {
      console.log('🧹 Clearing user session and redirecting...');
      setUser(null);
      setIsLoading(false);
      // Redirect to login
      window.location.href = '/login';
    }
  }, []);

  const refreshUser = useCallback(async () => {
    try {
      if (!tokenManager.getToken()) {
        console.log('🔒 No token found, skipping user refresh');
        return;
      }

      console.log('🔄 Refreshing user data...');
      const userData = await authAPI.getCurrentUser();
      console.log('✅ User data refreshed successfully:', userData);
      setUser(userData);
    } catch (error) {
      console.error('❌ Failed to refresh user:', error);
      // If we can't get user data, clear the session
      console.log('🔄 Clearing session due to refresh failure...');
      tokenManager.clearAll();
      setUser(null);
    }
  }, []);

  const login = useCallback(async (credentials: LoginCredentials) => {
    try {
      setIsLoading(true);
      setError(null);

      const response = await authAPI.login(credentials);
      
      // Get user data after successful login
      const userData = await authAPI.getCurrentUser();
      setUser(userData);
      
      // Log successful login
      if (config.dev.enableDevTools) {
        console.log('Login successful:', userData.email, 'Role:', userData.role);
      }
    } catch (error) {
      console.error('Login error:', error);
      
      if (isApiError(error)) {
        setError(error.message);
      } else {
        setError('Login failed. Please try again.');
      }
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const register = useCallback(async (userData: RegisterData) => {
    try {
      setIsLoading(true);
      setError(null);

      const newUser = await authAPI.register(userData);
      
      // After registration, automatically log in the user
      await login({ 
        email: userData.email, 
        password: userData.password 
      });
      
      if (config.dev.enableDevTools) {
        console.log('Registration successful:', newUser.email);
      }
    } catch (error) {
      console.error('Registration error:', error);
      
      if (isApiError(error)) {
        setError(error.message);
      } else {
        setError('Registration failed. Please try again.');
      }
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [login]);

  // Initialize auth state on mount
  useEffect(() => {
    const initializeAuth = async () => {
      const token = tokenManager.getToken();
      
      if (token) {
        try {
          await refreshUser();
        } catch (error) {
          console.error('Auth initialization failed:', error);
          tokenManager.clearAll();
        }
      }
      
      setIsLoading(false);
    };

    initializeAuth();
  }, [refreshUser]);

  // Set up periodic token refresh if user is authenticated
  useEffect(() => {
    if (!isAuthenticated) return;

    const refreshInterval = setInterval(async () => {
      try {
        await authAPI.refresh();
        if (config.dev.enableDevTools) {
          console.log('Token refreshed successfully');
        }
      } catch (error) {
        console.error('Token refresh failed:', error);
        // Token refresh failed, logout user
        logout();
      }
    }, 15 * 60 * 1000); // Refresh every 15 minutes

    return () => clearInterval(refreshInterval);
  }, [isAuthenticated, logout]);

  // Handle storage events (logout from other tabs)
  useEffect(() => {
    const handleStorageChange = (e: StorageEvent) => {
      if (e.key === config.auth.tokenKey && !e.newValue) {
        // Token was removed from storage, logout user
        setUser(null);
        window.location.href = '/login';
      }
    };

    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, []);

  const value: AuthContextType = {
    user,
    isAuthenticated,
    isLoading,
    error,
    login,
    register,
    logout,
    clearError,
    refreshUser,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
