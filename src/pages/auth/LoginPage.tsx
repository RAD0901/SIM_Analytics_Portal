import { AlertCircle, Check, Eye, EyeOff, Loader2, User, Lock } from 'lucide-react';
import React, { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import config from '../../config/environment';
import { useAuth } from '../../contexts/AuthContext';
import { useTheme } from '../../contexts/ThemeContext';
import { isValidEmail } from '../../lib/utils';
import { LoginCredentials } from '../../types';

interface LocationState {
  from?: {
    pathname: string;
  };
  message?: string;
}

const LoginPage: React.FC = () => {
  const [formData, setFormData] = useState<LoginCredentials>({
    email: '',
    password: '',
  });
  const [showPassword, setShowPassword] = useState(false);
  const [validationErrors, setValidationErrors] = useState<Record<string, string>>({});
  const [rememberMe, setRememberMe] = useState(false);
  
  const { login, isLoading, error, clearError } = useAuth();
  const { setProvider, availableProviders, currentTheme, isProviderThemesEnabled } = useTheme();
  const navigate = useNavigate();
  const location = useLocation();

  const state = location.state as LocationState;
  const redirectPath = state?.from?.pathname || '/dashboard';
  const redirectMessage = state?.message;

  // Clear error when component mounts or when user types
  useEffect(() => {
    clearError();
  }, [clearError]);

  useEffect(() => {
    if (formData.email || formData.password) {
      clearError();
      setValidationErrors({});
    }
  }, [formData.email, formData.password, clearError]);

  const validateForm = (): boolean => {
    const errors: Record<string, string> = {};

    if (!formData.email) {
      errors.email = 'Email is required';
    } else if (!isValidEmail(formData.email)) {
      errors.email = 'Please enter a valid email address';
    }

    if (!formData.password) {
      errors.password = 'Password is required';
    } else if (formData.password.length < 6) {
      errors.password = 'Password must be at least 6 characters';
    }

    setValidationErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    try {
      await login(formData);
      
      // Handle remember me functionality
      if (rememberMe) {
        localStorage.setItem('remember_email', formData.email);
      } else {
        localStorage.removeItem('remember_email');
      }
      
      navigate(redirectPath, { replace: true });
    } catch (err) {
      // Error is handled by the auth context
      console.error('Login failed:', err);
    }
  };

  const handleProviderChange = (provider: string) => {
    setProvider(provider);
  };

  // Load remembered email on mount
  useEffect(() => {
    const rememberedEmail = localStorage.getItem('remember_email');
    if (rememberedEmail) {
      setFormData(prev => ({ ...prev, email: rememberedEmail }));
      setRememberMe(true);
    }
  }, []);

  return (
    <div 
      className={`min-h-screen bg-slate-900 flex items-center justify-center p-4 provider-${currentTheme.name.toLowerCase()} cryptix-container`}
    >
      {/* Cryptix ambient glow effect */}
      <div className="cryptix-ambient-glow"></div>
      
      <div className="relative w-full max-w-md cryptix-card">
        <div className="cryptix-card-glow"></div>
        
        <div className="relative z-10 bg-slate-800/90 backdrop-blur-xl rounded-2xl shadow-2xl p-8 border border-slate-700/50">
          {/* Logo and branding */}
          <div className="text-center mb-8">
            <div className="w-16 h-16 bg-gradient-to-br from-teal-400 to-cyan-500 rounded-2xl mx-auto mb-4 flex items-center justify-center cryptix-logo-glow">
              <div className="w-8 h-8 bg-white rounded-lg flex items-center justify-center">
                <span className="text-teal-600 font-bold text-lg">S</span>
              </div>
            </div>
            <h1 className="text-2xl font-bold text-white">
              {isProviderThemesEnabled ? `${currentTheme.name} ` : ''}SIM Analytics
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              Sign in to access your analytics dashboard
            </p>
          </div>

          {/* Provider Selection (if themes enabled) */}
          {isProviderThemesEnabled && (
            <div className="mb-6">
              <label className="text-sm font-medium text-slate-300 mb-2 block">
                Network Provider
              </label>
              
              <div className="relative">
                <select 
                  className="w-full h-12 px-4 py-3 text-sm bg-slate-700/50 border border-slate-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500 focus:border-teal-500 appearance-none cursor-pointer cryptix-input-glow"
                  onChange={(e) => handleProviderChange(e.target.value)}
                  value={currentTheme.name.toLowerCase()}
                >
                  <option value="">Select provider</option>
                  {availableProviders.map((provider) => (
                    <option key={provider} value={provider} className="bg-slate-700 text-white">
                      {provider.toUpperCase()}
                    </option>
                  ))}
                </select>
                <div className="absolute inset-y-0 right-0 flex items-center pr-4 pointer-events-none">
                  <svg className="h-5 w-5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                  </svg>
                </div>
              </div>
            </div>
          )}

          {/* Redirect message */}
          {redirectMessage && (
            <div className="mb-6 p-4 bg-blue-500/10 border border-blue-500/20 rounded-xl">
              <div className="flex items-center gap-3">
                <AlertCircle className="h-5 w-5 text-blue-400" />
                <p className="text-blue-300 text-sm">{redirectMessage}</p>
              </div>
            </div>
          )}

          {/* Login error */}
          {error && (
            <div className="mb-6 p-4 bg-red-500/10 border border-red-500/20 rounded-xl">
              <div className="flex items-center gap-3">
                <AlertCircle className="h-5 w-5 text-red-400" />
                <p className="text-red-300 text-sm">{error}</p>
              </div>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Email Field */}
            <div>
              <label htmlFor="email" className="text-sm font-medium text-slate-300 mb-2 block">
                Email Address
              </label>
              <div className="relative">
                <User className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400 w-5 h-5" />
                <Input
                  id="email"
                  type="email"
                  placeholder="Enter your email"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  className={`pl-10 h-12 bg-slate-700/50 border-slate-600 text-white placeholder-slate-400 cryptix-input-glow focus:border-teal-500 ${
                    validationErrors.email ? 'border-red-500 focus:border-red-500' : ''
                  }`}
                  disabled={isLoading}
                />
              </div>
              {validationErrors.email && (
                <p className="text-sm text-red-400 mt-1">{validationErrors.email}</p>
              )}
            </div>

            {/* Password Field */}
            <div>
              <label htmlFor="password" className="text-sm font-medium text-slate-300 mb-2 block">
                Password
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400 w-5 h-5" />
                <Input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  placeholder="Enter your password"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  className={`pl-10 pr-10 h-12 bg-slate-700/50 border-slate-600 text-white placeholder-slate-400 cryptix-input-glow focus:border-teal-500 ${
                    validationErrors.password ? 'border-red-500 focus:border-red-500' : ''
                  }`}
                  disabled={isLoading}
                />
                <button
                  type="button"
                  className="absolute right-3 top-1/2 transform -translate-y-1/2 text-slate-400 hover:text-slate-300"
                  onClick={() => setShowPassword(!showPassword)}
                  disabled={isLoading}
                >
                  {showPassword ? (
                    <EyeOff className="h-5 w-5" />
                  ) : (
                    <Eye className="h-5 w-5" />
                  )}
                </button>
              </div>
              {validationErrors.password && (
                <p className="text-sm text-red-400 mt-1">{validationErrors.password}</p>
              )}
            </div>

            {/* Remember Me & Forgot Password */}
            <div className="flex items-center justify-between text-sm">
              <label className="flex items-center">
                <input
                  id="remember"
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  className="rounded border-slate-600 bg-slate-700 text-teal-500 focus:ring-teal-500"
                  disabled={isLoading}
                />
                <span className="ml-2 text-slate-300">Remember me</span>
              </label>
              <Link 
                to="/forgot-password" 
                className="text-teal-400 hover:text-teal-300 font-medium"
              >
                Forgot password?
              </Link>
            </div>

            {/* Submit Button */}
            <Button
              type="submit"
              className={`w-full h-12 text-white font-medium rounded-lg cryptix-button-glow transition-all duration-200 ${
                currentTheme.name.toLowerCase() === 'vodacom' 
                  ? 'bg-gradient-to-r from-red-600 to-red-500 hover:from-red-700 hover:to-red-600'
                  : currentTheme.name.toLowerCase() === 'mtn'
                  ? 'bg-gradient-to-r from-yellow-500 to-yellow-400 hover:from-yellow-600 hover:to-yellow-500'
                  : currentTheme.name.toLowerCase() === 'telkom'
                  ? 'bg-gradient-to-r from-blue-600 to-blue-500 hover:from-blue-700 hover:to-blue-600'
                  : currentTheme.name.toLowerCase() === 'airtel'
                  ? 'bg-gradient-to-r from-orange-600 to-orange-500 hover:from-orange-700 hover:to-orange-600'
                  : 'bg-gradient-to-r from-teal-500 to-cyan-500 hover:from-teal-600 hover:to-cyan-600'
              }`}
              disabled={isLoading}
            >
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                  Signing in...
                </>
              ) : (
                'Sign In'
              )}
            </Button>
          </form>

          {/* Development Mode Notice */}
          {config.dev.enableDevTools && (
            <div className="mt-6 p-4 bg-blue-500/10 border border-blue-500/20 rounded-xl">
              <div className="flex items-center mb-2">
                <Check className="h-4 w-4 text-blue-400 mr-2" />
                <span className="text-sm text-blue-300 font-medium">Development Mode:</span>
              </div>
              <p className="text-sm text-blue-400">
                Use admin@example.com / admin123 for testing
              </p>
            </div>
          )}

          {/* Sign Up Link */}
          <div className="mt-8 text-center">
            <p className="text-slate-400 text-sm">
              Don't have an account?{' '}
              <Link 
                to="/register" 
                className="text-teal-400 hover:text-teal-300 font-medium"
              >
                Sign up
              </Link>
            </p>
          </div>

          {/* Footer */}
          <div className="mt-6 text-center">
            <p className="text-xs text-slate-500">
              © 2024 SIM Analytics Platform. All rights reserved.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
