import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';
import { ProviderTheme, PROVIDER_THEMES } from '../config/environment';
import config from '../config/environment';

export type ThemeMode = 'light' | 'dark' | 'system';

interface ThemeContextType {
  currentTheme: ProviderTheme;
  selectedProvider: string;
  setProvider: (provider: string) => void;
  availableProviders: string[];
  isProviderThemesEnabled: boolean;
  // New theme mode properties
  themeMode: ThemeMode;
  setThemeMode: (mode: ThemeMode) => void;
  isDarkMode: boolean;
  toggleTheme: () => void;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (context === undefined) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};

interface ThemeProviderProps {
  children: React.ReactNode;
}

const THEME_STORAGE_KEY = 'sim_analytics_selected_provider';
const THEME_MODE_STORAGE_KEY = 'sim_analytics_theme_mode';

export const ThemeProvider: React.FC<ThemeProviderProps> = ({ children }) => {
  const [selectedProvider, setSelectedProvider] = useState<string>(
    () => {
      const saved = localStorage.getItem(THEME_STORAGE_KEY);
      return saved || config.theme.defaultProvider;
    }
  );

  const [themeMode, setThemeModeState] = useState<ThemeMode>(
    () => {
      const saved = localStorage.getItem(THEME_MODE_STORAGE_KEY) as ThemeMode;
      return saved || 'system';
    }
  );

  const [isDarkMode, setIsDarkMode] = useState<boolean>(() => {
    if (themeMode === 'system') {
      return window.matchMedia('(prefers-color-scheme: dark)').matches;
    }
    return themeMode === 'dark';
  });

  const availableProviders = Object.keys(PROVIDER_THEMES);
  const currentTheme = PROVIDER_THEMES[selectedProvider] || PROVIDER_THEMES.default;
  const isProviderThemesEnabled = config.theme.enableProviderThemes;

  const setProvider = useCallback((provider: string) => {
    if (PROVIDER_THEMES[provider]) {
      setSelectedProvider(provider);
      localStorage.setItem(THEME_STORAGE_KEY, provider);
      
      if (config.dev.enableDevTools) {
        console.log('Provider theme changed to:', provider);
      }
    }
  }, []);

  const setThemeMode = useCallback((mode: ThemeMode) => {
    setThemeModeState(mode);
    localStorage.setItem(THEME_MODE_STORAGE_KEY, mode);
    
    if (mode === 'system') {
      const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      setIsDarkMode(systemPrefersDark);
    } else {
      setIsDarkMode(mode === 'dark');
    }
  }, []);

  const toggleTheme = useCallback(() => {
    const newMode = isDarkMode ? 'light' : 'dark';
    setThemeMode(newMode);
  }, [isDarkMode, setThemeMode]);

  // Listen for system theme changes
  useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    
    const handleChange = (e: MediaQueryListEvent) => {
      if (themeMode === 'system') {
        setIsDarkMode(e.matches);
      }
    };

    mediaQuery.addEventListener('change', handleChange);
    
    return () => {
      mediaQuery.removeEventListener('change', handleChange);
    };
  }, [themeMode]);

  // Apply theme classes to document
  useEffect(() => {
    const root = document.documentElement;
    
    // Remove existing theme classes
    root.classList.remove('light', 'dark', 'light-mode', 'dark-mode');
    
    // Add new theme classes
    if (isDarkMode) {
      root.classList.add('dark', 'dark-mode');
    } else {
      root.classList.add('light-mode');
    }
    
    // Apply provider theme if enabled
    if (isProviderThemesEnabled) {
      // Remove existing provider classes
      Object.keys(PROVIDER_THEMES).forEach(provider => {
        root.classList.remove(`provider-${provider}`);
      });
      
      // Add current provider class
      root.classList.add(`provider-${selectedProvider}`);
    }
  }, [isDarkMode, selectedProvider, isProviderThemesEnabled]);

  return (
    <ThemeContext.Provider
      value={{
        currentTheme,
        selectedProvider,
        setProvider,
        availableProviders,
        isProviderThemesEnabled,
        themeMode,
        setThemeMode,
        isDarkMode,
        toggleTheme,
      }}
    >
      {children}
    </ThemeContext.Provider>
  );
};