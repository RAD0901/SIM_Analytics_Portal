import React, { useState } from 'react';
import { 
  Settings, 
  Palette, 
  Database, 
  Bell,
  Shield,
  Download,
  Save
} from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';

const SettingsPage: React.FC = () => {
  const { isDarkMode, selectedProvider, setProvider, themeMode, setThemeMode } = useTheme();
  const [notifications, setNotifications] = useState({
    emailReports: true,
    importAlerts: true,
    analysisUpdates: false,
    systemMaintenance: true
  });
  
  const [preferences, setPreferences] = useState({
    defaultReportFormat: 'excel',
    autoImportSchedule: 'weekly',
    dataRetentionDays: 90
  });

  const providerOptions = ['mtn', 'vodacom', 'airtel', 'telkom'];
  const themeOptions = [
    { value: 'light', label: 'Light' },
    { value: 'dark', label: 'Dark' },
    { value: 'system', label: 'System' }
  ];

  const handleSaveSettings = () => {
    alert('Settings saved successfully!');
  };

  return (
    <div className={`min-h-screen transition-colors duration-300 provider-${selectedProvider} ${
      isDarkMode ? 'dark-mode' : 'light-mode'
    }`}>
      <div className="cryptix-ambient-glow fixed inset-0 pointer-events-none" />
      
      <div className="relative z-10 space-y-6">
        {/* Header */}
        <div className={`cryptix-card rounded-xl p-6 ${
          isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
        } backdrop-blur-sm border ${
          isDarkMode ? 'border-slate-700' : 'border-slate-200'
        }`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <Settings className={`w-8 h-8 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
              <div>
                <h1 className={`text-2xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                  Settings
                </h1>
                <p className={`${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                  Configure your platform preferences
                </p>
              </div>
            </div>
            <button
              onClick={handleSaveSettings}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-colors ${
                isDarkMode
                  ? 'bg-teal-600 hover:bg-teal-700 text-white'
                  : 'bg-teal-600 hover:bg-teal-700 text-white'
              }`}
            >
              <Save className="w-4 h-4" />
              <span>Save Settings</span>
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Theme & Appearance */}
          <div className={`cryptix-card rounded-xl p-6 ${
            isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
          } backdrop-blur-sm border ${
            isDarkMode ? 'border-slate-700' : 'border-slate-200'
          }`}>
            <div className="flex items-center space-x-3 mb-6">
              <Palette className={`w-6 h-6 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
              <h2 className={`text-lg font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Theme & Appearance
              </h2>
            </div>
            
            <div className="space-y-4">
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  isDarkMode ? 'text-slate-300' : 'text-slate-700'
                }`}>
                  Theme Mode
                </label>
                <select
                  value={themeMode}
                  onChange={(e) => setThemeMode(e.target.value as any)}
                  className={`w-full px-3 py-2 border rounded-lg ${
                    isDarkMode 
                      ? 'bg-slate-700 border-slate-600 text-white' 
                      : 'bg-white border-slate-300 text-slate-900'
                  } focus:ring-2 focus:ring-teal-500 focus:border-teal-500`}
                >
                  {themeOptions.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  isDarkMode ? 'text-slate-300' : 'text-slate-700'
                }`}>
                  Provider Theme
                </label>
                <select
                  value={selectedProvider}
                  onChange={(e) => setProvider(e.target.value)}
                  className={`w-full px-3 py-2 border rounded-lg ${
                    isDarkMode 
                      ? 'bg-slate-700 border-slate-600 text-white' 
                      : 'bg-white border-slate-300 text-slate-900'
                  } focus:ring-2 focus:ring-teal-500 focus:border-teal-500`}
                >
                  {providerOptions.map((provider) => (
                    <option key={provider} value={provider}>
                      {provider.charAt(0).toUpperCase() + provider.slice(1)}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Notifications */}
          <div className={`cryptix-card rounded-xl p-6 ${
            isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
          } backdrop-blur-sm border ${
            isDarkMode ? 'border-slate-700' : 'border-slate-200'
          }`}>
            <div className="flex items-center space-x-3 mb-6">
              <Bell className={`w-6 h-6 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
              <h2 className={`text-lg font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Notifications
              </h2>
            </div>
            
            <div className="space-y-4">
              {Object.entries(notifications).map(([key, value]) => (
                <div key={key} className="flex items-center justify-between">
                  <label className={`text-sm font-medium ${
                    isDarkMode ? 'text-slate-300' : 'text-slate-700'
                  }`}>
                    {key.replace(/([A-Z])/g, ' $1').replace(/^./, str => str.toUpperCase())}
                  </label>
                  <input
                    type="checkbox"
                    checked={value}
                    onChange={(e) => setNotifications(prev => ({
                      ...prev,
                      [key]: e.target.checked
                    }))}
                    className="h-4 w-4 text-teal-600 focus:ring-teal-500 border-slate-300 rounded"
                  />
                </div>
              ))}
            </div>
          </div>

          {/* Data & Storage */}
          <div className={`cryptix-card rounded-xl p-6 ${
            isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
          } backdrop-blur-sm border ${
            isDarkMode ? 'border-slate-700' : 'border-slate-200'
          }`}>
            <div className="flex items-center space-x-3 mb-6">
              <Database className={`w-6 h-6 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
              <h2 className={`text-lg font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Data & Storage
              </h2>
            </div>
            
            <div className="space-y-4">
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  isDarkMode ? 'text-slate-300' : 'text-slate-700'
                }`}>
                  Default Report Format
                </label>
                <select
                  value={preferences.defaultReportFormat}
                  onChange={(e) => setPreferences(prev => ({
                    ...prev,
                    defaultReportFormat: e.target.value
                  }))}
                  className={`w-full px-3 py-2 border rounded-lg ${
                    isDarkMode 
                      ? 'bg-slate-700 border-slate-600 text-white' 
                      : 'bg-white border-slate-300 text-slate-900'
                  } focus:ring-2 focus:ring-teal-500 focus:border-teal-500`}
                >
                  <option value="excel">Excel (.xlsx)</option>
                  <option value="csv">CSV (.csv)</option>
                  <option value="pdf">PDF (.pdf)</option>
                </select>
              </div>

              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  isDarkMode ? 'text-slate-300' : 'text-slate-700'
                }`}>
                  Data Retention (Days)
                </label>
                <input
                  type="number"
                  value={preferences.dataRetentionDays}
                  onChange={(e) => setPreferences(prev => ({
                    ...prev,
                    dataRetentionDays: parseInt(e.target.value)
                  }))}
                  className={`w-full px-3 py-2 border rounded-lg ${
                    isDarkMode 
                      ? 'bg-slate-700 border-slate-600 text-white' 
                      : 'bg-white border-slate-300 text-slate-900'
                  } focus:ring-2 focus:ring-teal-500 focus:border-teal-500`}
                />
              </div>
            </div>
          </div>

          {/* System & Security */}
          <div className={`cryptix-card rounded-xl p-6 ${
            isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
          } backdrop-blur-sm border ${
            isDarkMode ? 'border-slate-700' : 'border-slate-200'
          }`}>
            <div className="flex items-center space-x-3 mb-6">
              <Shield className={`w-6 h-6 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
              <h2 className={`text-lg font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                System & Security
              </h2>
            </div>
            
            <div className="space-y-4">
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  isDarkMode ? 'text-slate-300' : 'text-slate-700'
                }`}>
                  Auto Import Schedule
                </label>
                <select
                  value={preferences.autoImportSchedule}
                  onChange={(e) => setPreferences(prev => ({
                    ...prev,
                    autoImportSchedule: e.target.value
                  }))}
                  className={`w-full px-3 py-2 border rounded-lg ${
                    isDarkMode 
                      ? 'bg-slate-700 border-slate-600 text-white' 
                      : 'bg-white border-slate-300 text-slate-900'
                  } focus:ring-2 focus:ring-teal-500 focus:border-teal-500`}
                >
                  <option value="disabled">Disabled</option>
                  <option value="daily">Daily</option>
                  <option value="weekly">Weekly</option>
                  <option value="monthly">Monthly</option>
                </select>
              </div>

              <button
                className={`flex items-center space-x-2 w-full px-4 py-2 border border-dashed rounded-lg font-medium transition-colors ${
                  isDarkMode
                    ? 'border-slate-600 text-slate-400 hover:border-slate-500 hover:text-slate-300'
                    : 'border-slate-300 text-slate-600 hover:border-slate-400 hover:text-slate-700'
                }`}
              >
                <Download className="w-4 h-4" />
                <span>Export Configuration</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;
