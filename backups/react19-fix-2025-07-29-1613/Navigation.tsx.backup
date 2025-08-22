import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { 
  BarChart3, 
  Upload, 
  FileText, 
  Settings, 
  Users, 
  Home,
  Database,
  TrendingUp
} from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { useTheme } from '../../contexts/ThemeContext';

interface NavItem {
  path: string;
  label: string;
  icon: React.ReactNode;
  requiredRole?: string;
}

const Navigation: React.FC = () => {
  const location = useLocation();
  const { user } = useAuth();
  const { isDarkMode } = useTheme();

  const navItems: NavItem[] = [
    {
      path: '/dashboard',
      label: 'Dashboard',
      icon: <Home className="w-5 h-5" />
    },
    {
      path: '/analysis',
      label: 'Analysis',
      icon: <BarChart3 className="w-5 h-5" />
    },
    {
      path: '/import',
      label: 'Import Data',
      icon: <Upload className="w-5 h-5" />
    },
    {
      path: '/reports',
      label: 'Reports',
      icon: <FileText className="w-5 h-5" />
    },
    {
      path: '/analytics',
      label: 'Analytics',
      icon: <TrendingUp className="w-5 h-5" />
    },
    {
      path: '/settings',
      label: 'Settings',
      icon: <Settings className="w-5 h-5" />
    },
    {
      path: '/admin',
      label: 'Admin',
      icon: <Users className="w-5 h-5" />,
      requiredRole: 'Admin'
    }
  ];

  const filteredNavItems = navItems.filter(item => {
    if (!item.requiredRole) return true;
    return user?.role === item.requiredRole;
  });

  const isActivePath = (path: string) => {
    if (path === '/dashboard') {
      return location.pathname === '/' || location.pathname === '/dashboard';
    }
    return location.pathname.startsWith(path);
  };

  return (
    <nav className={`w-64 h-screen fixed left-0 top-0 border-r transition-colors duration-300 ${
      isDarkMode 
        ? 'bg-slate-800 border-slate-700' 
        : 'bg-white border-slate-200'
    }`}>
      <div className="p-6">
        <div className="flex items-center space-x-3 mb-8">
          <Database className={`w-8 h-8 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
          <div>
            <h2 className={`text-lg font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
              SIM Analytics
            </h2>
            <p className={`text-sm ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
              Platform
            </p>
          </div>
        </div>

        <ul className="space-y-2">
          {filteredNavItems.map((item) => (
            <li key={item.path}>
              <Link
                to={item.path}
                className={`
                  flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200
                  ${isActivePath(item.path)
                    ? isDarkMode
                      ? 'bg-teal-900/50 text-teal-300 border border-teal-700'
                      : 'bg-teal-50 text-teal-700 border border-teal-200'
                    : isDarkMode
                      ? 'text-slate-300 hover:bg-slate-700 hover:text-white'
                      : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                  }
                `}
              >
                {item.icon}
                <span className="font-medium">{item.label}</span>
              </Link>
            </li>
          ))}
        </ul>
      </div>

      {/* User info at bottom */}
      <div className={`absolute bottom-0 left-0 right-0 p-6 border-t ${
        isDarkMode ? 'border-slate-700' : 'border-slate-200'
      }`}>
        <div className="flex items-center space-x-3">
          <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
            isDarkMode ? 'bg-slate-700' : 'bg-slate-200'
          }`}>
            <span className={`text-sm font-medium ${
              isDarkMode ? 'text-white' : 'text-slate-700'
            }`}>
              {user?.name?.charAt(0).toUpperCase() || 'U'}
            </span>
          </div>
          <div className="flex-1 min-w-0">
            <p className={`text-sm font-medium truncate ${
              isDarkMode ? 'text-white' : 'text-slate-900'
            }`}>
              {user?.name || 'User'}
            </p>
            <p className={`text-xs truncate ${
              isDarkMode ? 'text-slate-400' : 'text-slate-500'
            }`}>
              {user?.role || 'User'}
            </p>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navigation;
