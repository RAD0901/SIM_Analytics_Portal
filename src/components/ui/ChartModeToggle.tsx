import React from 'react';
import { Monitor, Box, Info } from 'lucide-react';
import { useChartMode } from '../../contexts/ChartModeContext';
import { useTheme } from '../../contexts/ThemeContext';

interface ChartModeToggleProps {
  className?: string;
  showInfo?: boolean;
}

export const ChartModeToggle: React.FC<ChartModeToggleProps> = ({ 
  className = '', 
  showInfo = false 
}) => {
  const { mode, setMode, is3DSupported, capabilities, isLoading } = useChartMode();
  const { isDarkMode } = useTheme();

  if (isLoading) {
    return (
      <div className={`flex items-center space-x-2 ${className}`}>
        <div className="animate-pulse">
          <div className={`h-8 w-16 rounded ${isDarkMode ? 'bg-slate-700' : 'bg-slate-200'}`} />
        </div>
      </div>
    );
  }

  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      <div className={`flex rounded-lg p-1 ${
        isDarkMode ? 'bg-slate-800' : 'bg-slate-100'
      }`}>
        <button
          onClick={() => setMode('2d')}
          className={`flex items-center space-x-1 px-3 py-1 rounded-md text-sm font-medium transition-all duration-200 ${
            mode === '2d'
              ? isDarkMode
                ? 'bg-blue-600 text-white shadow-md'
                : 'bg-blue-500 text-white shadow-md'
              : isDarkMode
                ? 'text-slate-300 hover:text-white hover:bg-slate-700'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200'
          }`}
        >
          <Monitor size={16} />
          <span>2D</span>
        </button>
        
        <button
          onClick={() => setMode('3d')}
          disabled={!is3DSupported}
          className={`flex items-center space-x-1 px-3 py-1 rounded-md text-sm font-medium transition-all duration-200 ${
            mode === '3d'
              ? isDarkMode
                ? 'bg-purple-600 text-white shadow-md'
                : 'bg-purple-500 text-white shadow-md'
              : is3DSupported
                ? isDarkMode
                  ? 'text-slate-300 hover:text-white hover:bg-slate-700'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200'
                : isDarkMode
                  ? 'text-slate-500 cursor-not-allowed'
                  : 'text-slate-400 cursor-not-allowed'
          }`}
          title={!is3DSupported ? 'Your system does not support 3D charts' : 'Switch to 3D charts'}
        >
          <Box size={16} />
          <span>3D</span>
        </button>
      </div>

      {showInfo && capabilities && (
        <div className="relative group">
          <Info 
            size={16} 
            className={`${
              isDarkMode ? 'text-slate-400 hover:text-slate-300' : 'text-slate-500 hover:text-slate-600'
            } cursor-help`}
          />
          <div className={`absolute left-0 top-8 w-64 p-3 rounded-lg shadow-lg z-50 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 ${
            isDarkMode ? 'bg-slate-800 border border-slate-600' : 'bg-white border border-slate-200'
          }`}>
            <div className={`text-xs space-y-1 ${isDarkMode ? 'text-slate-300' : 'text-slate-600'}`}>
              <div><strong>WebGL:</strong> {capabilities.hasWebGL ? '✓' : '✗'}</div>
              <div><strong>WebGL2:</strong> {capabilities.hasWebGL2 ? '✓' : '✗'}</div>
              <div><strong>Renderer:</strong> {capabilities.renderer}</div>
              <div><strong>Compatible:</strong> {capabilities.isCompatible ? '✓' : '✗'}</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
