import React from 'react';
import { Moon, Sun, Monitor } from 'lucide-react';
import { useTheme, ThemeMode } from '../../contexts/ThemeContext';

interface ThemeToggleProps {
  className?: string;
  showLabel?: boolean;
}

const ThemeToggle: React.FC<ThemeToggleProps> = ({ className = '', showLabel = false }) => {
  const { themeMode, setThemeMode, isDarkMode } = useTheme();

  const modes: { mode: ThemeMode; icon: React.ReactNode; label: string }[] = [
    { mode: 'light', icon: <Sun className="h-4 w-4" />, label: 'Light' },
    { mode: 'dark', icon: <Moon className="h-4 w-4" />, label: 'Dark' },
    { mode: 'system', icon: <Monitor className="h-4 w-4" />, label: 'System' },
  ];

  return (
    <div className={`flex items-center ${className}`}>
      {showLabel && (
        <span className="text-sm font-medium text-slate-600 dark:text-slate-400 mr-3">
          Theme:
        </span>
      )}
      
      <div className="flex items-center bg-slate-100 dark:bg-slate-800 rounded-lg p-1">
        {modes.map(({ mode, icon, label }) => (
          <button
            key={mode}
            onClick={() => setThemeMode(mode)}
            className={`
              flex items-center gap-2 px-3 py-1.5 rounded-md text-sm font-medium transition-all
              ${
                themeMode === mode
                  ? 'bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-sm'
                  : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
              }
            `}
            title={`Switch to ${label.toLowerCase()} mode`}
          >
            {icon}
            {showLabel && <span className="hidden sm:inline">{label}</span>}
          </button>
        ))}
      </div>
    </div>
  );
};

export default ThemeToggle;
