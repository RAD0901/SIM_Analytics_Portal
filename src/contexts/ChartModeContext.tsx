import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { is3DChartsSupported, detectWebGLCapabilities, WebGLCapabilities } from '../utils/webglDetection';

export type ChartMode = '2d' | '3d';

interface ChartModeContextType {
  mode: ChartMode;
  setMode: (mode: ChartMode) => void;
  is3DSupported: boolean;
  capabilities: WebGLCapabilities | null;
  isLoading: boolean;
}

const ChartModeContext = createContext<ChartModeContextType | undefined>(undefined);

interface ChartModeProviderProps {
  children: ReactNode;
}

export const ChartModeProvider: React.FC<ChartModeProviderProps> = ({ children }) => {
  const [mode, setMode] = useState<ChartMode>('2d'); // Default to 2D for compatibility
  const [is3DSupported, setIs3DSupported] = useState(false);
  const [capabilities, setCapabilities] = useState<WebGLCapabilities | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check WebGL capabilities on mount
    const checkCapabilities = async () => {
      try {
        const caps = detectWebGLCapabilities();
        setCapabilities(caps);
        setIs3DSupported(caps.isCompatible);
        
        // Load user preference from localStorage
        const savedMode = localStorage.getItem('chartMode') as ChartMode;
        if (savedMode === '3d' && caps.isCompatible) {
          setMode('3d');
        } else {
          setMode('2d');
        }
      } catch (error) {
        console.warn('Failed to detect 3D capabilities:', error);
        setIs3DSupported(false);
        setMode('2d');
      } finally {
        setIsLoading(false);
      }
    };

    checkCapabilities();
  }, []);

  const handleSetMode = (newMode: ChartMode) => {
    if (newMode === '3d' && !is3DSupported) {
      console.warn('3D mode not supported, staying in 2D mode');
      return;
    }
    
    setMode(newMode);
    localStorage.setItem('chartMode', newMode);
  };

  const value: ChartModeContextType = {
    mode,
    setMode: handleSetMode,
    is3DSupported,
    capabilities,
    isLoading
  };

  return (
    <ChartModeContext.Provider value={value}>
      {children}
    </ChartModeContext.Provider>
  );
};

export const useChartMode = (): ChartModeContextType => {
  const context = useContext(ChartModeContext);
  if (context === undefined) {
    throw new Error('useChartMode must be used within a ChartModeProvider');
  }
  return context;
};
