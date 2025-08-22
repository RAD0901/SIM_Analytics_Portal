import { AlertTriangle, BarChart3, CheckCircle, ChevronDown, DollarSign, LogOut, RefreshCw, TrendingUp, UserCheck } from 'lucide-react';
import { useEffect, useState, useRef } from 'react';
import { createPortal } from 'react-dom';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import {
    Area,
    AreaChart,
    Bar,
    BarChart,
    CartesianGrid,
    ResponsiveContainer,
    Tooltip,
    XAxis,
    YAxis
} from 'recharts';
import { AppDispatch, RootState } from '../../store';
import { clearError, fetchDashboardMetrics, setMockData } from '../../store/slices/dashboardSlice';
import { useTheme } from '../../contexts/ThemeContext';
import { useAuth } from '../../contexts/AuthContext';
import { PROVIDER_THEMES } from '../../config/environment';
import HybridPieChart from '../../components/charts/HybridPieChart';

// Mock data for development
const mockDashboardData = {
  totalCancelledSims: 247,
  totalActiveNotLinked: 156,
  totalProviderOnly: 89,
  totalTechToolOnly: 134,
  potentialMonthlySavings: 275670.00, // ZAR equivalent (approximately 14,820 USD * 18.6 exchange rate)
  lastImportDate: new Date().toISOString(),
  monthlyTrend: [
    { month: '2024-07-01', cancelledSims: 198, savings: 221028.00 }, // ZAR equivalent
    { month: '2024-08-01', cancelledSims: 215, savings: 239940.00 }, // ZAR equivalent
    { month: '2024-09-01', cancelledSims: 234, savings: 261144.00 }, // ZAR equivalent
    { month: '2024-10-01', cancelledSims: 256, savings: 285696.00 }, // ZAR equivalent
    { month: '2024-11-01', cancelledSims: 241, savings: 268956.00 }, // ZAR equivalent
    { month: '2024-12-01', cancelledSims: 247, savings: 275670.00 }, // ZAR equivalent
  ]
};

// Provider-specific activity data
const providerActivities: Record<string, Array<{
  type: 'import' | 'analysis' | 'billing' | 'optimization';
  message: string;
  timestamp: Date;
  status: 'completed' | 'pending' | 'failed';
  records?: number;
  discrepancies?: number;
  provider: string;
}>> = {
  'mtn': [
    {
      type: 'import',
      message: 'MTN TNET data imported successfully',
      timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000),
      status: 'completed',
      records: 1247,
      provider: 'mtn'
    },
    {
      type: 'analysis',
      message: 'MTN SIM discrepancy analysis completed',
      timestamp: new Date(Date.now() - 4 * 60 * 60 * 1000),
      status: 'completed',
      discrepancies: 89,
      provider: 'mtn'
    },
    {
      type: 'billing',
      message: 'MTN billing optimization review',
      timestamp: new Date(Date.now() - 6 * 60 * 60 * 1000),
      status: 'completed',
      provider: 'mtn'
    }
  ],
  'vodacom': [
    {
      type: 'import',
      message: 'Vodacom SDR data imported successfully',
      timestamp: new Date(Date.now() - 1 * 60 * 60 * 1000),
      status: 'completed',
      records: 934,
      provider: 'vodacom'
    },
    {
      type: 'analysis',
      message: 'Vodacom SIM status verification completed',
      timestamp: new Date(Date.now() - 3 * 60 * 60 * 1000),
      status: 'completed',
      discrepancies: 67,
      provider: 'vodacom'
    },
    {
      type: 'optimization',
      message: 'Vodacom cost savings identified',
      timestamp: new Date(Date.now() - 5 * 60 * 60 * 1000),
      status: 'completed',
      provider: 'vodacom'
    }
  ],
  'airtel': [
    {
      type: 'import',
      message: 'Airtel billing data imported successfully',
      timestamp: new Date(Date.now() - 3 * 60 * 60 * 1000),
      status: 'completed',
      records: 456,
      provider: 'airtel'
    },
    {
      type: 'analysis',
      message: 'Airtel network audit completed',
      timestamp: new Date(Date.now() - 7 * 60 * 60 * 1000),
      status: 'completed',
      discrepancies: 23,
      provider: 'airtel'
    }
  ],
  'telkom': [
    {
      type: 'import',
      message: 'Telkom usage data imported successfully',
      timestamp: new Date(Date.now() - 2.5 * 60 * 60 * 1000),
      status: 'completed',
      records: 678,
      provider: 'telkom'
    },
    {
      type: 'analysis',
      message: 'Telkom SIM lifecycle analysis completed',
      timestamp: new Date(Date.now() - 5.5 * 60 * 60 * 1000),
      status: 'completed',
      discrepancies: 45,
      provider: 'telkom'
    }
  ],
  'vodafone': [
    {
      type: 'import',
      message: 'Vodafone network data imported successfully',
      timestamp: new Date(Date.now() - 1.5 * 60 * 60 * 1000),
      status: 'completed',
      records: 892,
      provider: 'vodafone'
    },
    {
      type: 'billing',
      message: 'Vodafone billing reconciliation completed',
      timestamp: new Date(Date.now() - 4.5 * 60 * 60 * 1000),
      status: 'completed',
      provider: 'vodafone'
    }
  ],
  'linksfield': [
    {
      type: 'import',
      message: 'Linksfield SIM inventory imported successfully',
      timestamp: new Date(Date.now() - 3.5 * 60 * 60 * 1000),
      status: 'completed',
      records: 234,
      provider: 'linksfield'
    },
    {
      type: 'optimization',
      message: 'Linksfield cost optimization analysis completed',
      timestamp: new Date(Date.now() - 6.5 * 60 * 60 * 1000),
      status: 'completed',
      provider: 'linksfield'
    }
  ],
  'cellc': [
    {
      type: 'import',
      message: 'Cell C billing data imported successfully',
      timestamp: new Date(Date.now() - 2.2 * 60 * 60 * 1000),
      status: 'completed',
      records: 567,
      provider: 'cellc'
    },
    {
      type: 'analysis',
      message: 'Cell C SIM usage pattern analysis completed',
      timestamp: new Date(Date.now() - 7.5 * 60 * 60 * 1000),
      status: 'completed',
      discrepancies: 34,
      provider: 'cellc'
    }
  ]
};

const DashboardPage = () => {
  const dispatch = useDispatch<AppDispatch>();
  const navigate = useNavigate();
  const { metrics, isLoading, error } = useSelector((state: RootState) => state.dashboard);
  const { isDarkMode, selectedProvider, setProvider, availableProviders } = useTheme();
  const { logout: authLogout, user } = useAuth();
  const [isLoggingOut, setIsLoggingOut] = useState(false);
  const [isSwitchingProvider, setIsSwitchingProvider] = useState(false);
  const [isProviderDropdownOpen, setIsProviderDropdownOpen] = useState(false);
  const [dropdownPosition, setDropdownPosition] = useState({ top: 0, right: 0 });
  const [hiddenSimMovementDataKeys, setHiddenSimMovementDataKeys] = useState<string[]>([]);
  const [hoveredSimMovementDataKey, setHoveredSimMovementDataKey] = useState<string | null>(null);
  const [selectedPeriod, setSelectedPeriod] = useState<'Monthly' | 'Quarterly' | 'Yearly'>('Monthly');
  const buttonRef = useRef<HTMLButtonElement>(null);

  // Get providers available to the current user
  // In a real app, this would come from user permissions or role
  const getUserProviders = () => {
    if (!user) return availableProviders;
    
    // Admin users get all providers
    if (user.role === 'Admin') {
      return ['mtn', 'vodacom', 'airtel', 'telkom', 'vodafone', 'linksfield', 'cellc']; // Use lowercase keys to match PROVIDER_THEMES
    }
    
    // For demo purposes, simulate user-specific providers
    // In production, this would be based on user permissions or profile
    const userProviderMap: Record<string, string[]> = {
      'Analyst': ['mtn', 'vodacom', 'vodafone', 'cellc'], // Analyst might have access to major networks
      'Viewer': [selectedProvider], // Viewer might only see their current provider
    };
    
    return userProviderMap[user.role] || ['mtn', 'vodacom', 'airtel', 'telkom', 'vodafone', 'linksfield', 'cellc'];
  };

  const userProviders = getUserProviders();
  const otherProviders = userProviders.filter(p => p !== selectedProvider);

  // Debug logging (remove in production)
  console.log('Current provider:', selectedProvider);
  console.log('Available providers:', availableProviders);
  console.log('User providers:', userProviders);
  console.log('Other providers:', otherProviders);

  // Calculate dropdown position
  const updateDropdownPosition = () => {
    if (buttonRef.current) {
      const rect = buttonRef.current.getBoundingClientRect();
      setDropdownPosition({
        top: rect.bottom + window.scrollY + 8, // 8px gap
        right: window.innerWidth - rect.right + window.scrollX
      });
    }
  };

  // Handle dropdown toggle
  const handleDropdownToggle = () => {
    if (!isProviderDropdownOpen) {
      updateDropdownPosition();
    }
    setIsProviderDropdownOpen(!isProviderDropdownOpen);
  };

  useEffect(() => {
    // Clear any existing errors and load mock data initially
    dispatch(clearError());
    dispatch(setMockData({
      metrics: mockDashboardData,
      activity: []
    }));
  }, [dispatch]);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      const target = event.target as Element;
      if (isProviderDropdownOpen && 
          !buttonRef.current?.contains(target) && 
          !target.closest('.provider-dropdown-portal')) {
        setIsProviderDropdownOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [isProviderDropdownOpen]);

  const handleRefresh = () => {
    dispatch(fetchDashboardMetrics());
  };

  const handleUseMockData = () => {
    dispatch(setMockData({
      metrics: mockDashboardData,
      activity: []
    }));
  };

  const handleLogout = async () => {
    if (isLoggingOut) return;
    
    const confirmed = window.confirm('Are you sure you want to logout?');
    if (!confirmed) return;
    
    try {
      setIsLoggingOut(true);
      await authLogout();
      // The authLogout function will handle the redirect to login
    } catch (error) {
      console.error('Logout failed:', error);
      setIsLoggingOut(false);
      alert('Logout failed. Please try again.');
    }
  };

  const handleSwitchProvider = async (newProvider: string) => {
    if (isSwitchingProvider) return;
    
    setIsSwitchingProvider(true);
    setIsProviderDropdownOpen(false);
    
    try {
      // Switch the provider using the theme context
      setProvider(newProvider);
      
      // Refresh dashboard data for the new provider
      dispatch(fetchDashboardMetrics());
      
    } catch (error) {
      console.error('Provider switch failed:', error);
      alert('Failed to switch provider. Please try again.');
    } finally {
      setIsSwitchingProvider(false);
    }
  };

  // Get provider display info
  const getProviderInfo = (provider: string) => {
    const colors = {
      'mtn': { bg: 'bg-yellow-400', shadow: 'shadow-yellow-400/50', ring: 'ring-yellow-400/20' },
      'vodacom': { bg: 'bg-red-400', shadow: 'shadow-red-400/50', ring: 'ring-red-400/20' },
      'airtel': { bg: 'bg-red-400', shadow: 'shadow-red-400/50', ring: 'ring-red-400/20' },
      'telkom': { bg: 'bg-blue-400', shadow: 'shadow-blue-400/50', ring: 'ring-blue-400/20' },
      'vodafone': { bg: 'bg-red-500', shadow: 'shadow-red-500/50', ring: 'ring-red-500/20' },
      'linksfield': { bg: 'bg-green-500', shadow: 'shadow-green-500/50', ring: 'ring-green-500/20' },
      'cellc': { bg: 'bg-purple-500', shadow: 'shadow-purple-500/50', ring: 'ring-purple-500/20' },
    };
    return colors[provider as keyof typeof colors] || colors['mtn'];
  };

  // Get current provider's recent activities
  const getCurrentProviderActivities = () => {
    const activities = providerActivities[selectedProvider] || [];
    // Sort by timestamp (most recent first)
    return activities.sort((a, b) => b.timestamp.getTime() - a.timestamp.getTime());
  };

  // Navigation handlers for dashboard cards
  const handleCardClick = (analysisType: string) => {
    navigate(`/analysis?tab=${analysisType}`);
  };

  // Handle interactive legend for SIM Movement chart
  const handleSimMovementLegendClick = (dataKey: string) => {
    setHiddenSimMovementDataKeys(prev => 
      prev.includes(dataKey) 
        ? prev.filter(key => key !== dataKey)
        : [...prev, dataKey]
    );
  };

  // Handle hover effects for SIM Movement chart
  const handleSimMovementLegendHover = (dataKey: string | null) => {
    setHoveredSimMovementDataKey(dataKey);
  };

  // Handle period selection for SIM Movement chart
  const handlePeriodSelection = (period: 'Monthly' | 'Quarterly' | 'Yearly') => {
    setSelectedPeriod(period);
  };

  if (isLoading) {
    return (
      <div className={`transition-colors duration-300 ${
        isDarkMode 
          ? 'bg-slate-900 cryptix-container dark-mode' 
          : 'bg-slate-50 light-mode'
      } provider-${selectedProvider}`}>
        <div className="cryptix-ambient-glow"></div>
        <div className="relative z-10 flex items-center justify-center h-96">
          <div className={`animate-spin rounded-full h-12 w-12 border-2 ${
            isDarkMode 
              ? 'border-slate-600 border-t-teal-400' 
              : 'border-slate-300 border-t-teal-500'
          }`}></div>
        </div>
      </div>
    );
  }

  const currentMetrics = metrics || mockDashboardData;

  // Prepare comprehensive SIM movement data for the new chart
  const simMovementData = currentMetrics.monthlyTrend?.map((trend) => {
    const baseDate = new Date(trend.month);
    const month = baseDate.toLocaleDateString('en-US', { month: 'short' });
    
    // Generate realistic movement data based on cancelled SIMs trend
    const cancelled = trend.cancelledSims;
    const monthIndex = new Date(trend.month).getMonth();
    
    // Use deterministic values based on month to ensure consistent display
    const newSims = Math.floor(cancelled * 1.15 + (monthIndex % 3) * 15 + 20); // New SIMs added
    const transferred = Math.floor(cancelled * 0.08 + (monthIndex % 3) * 3 + 3); // Transferred SIMs
    
    return {
      month,
      fullDate: baseDate,
      newSims: Math.max(newSims, 50), // Ensure minimum values for visibility
      cancelled: Math.max(cancelled, 20),
      transferred: Math.max(transferred, 2),
      netChange: newSims - cancelled,
      totalVolume: newSims + cancelled + transferred
    };
  }) || [];

  // Function to aggregate data based on selected period
  const getFilteredSimMovementData = () => {
    if (selectedPeriod === 'Monthly') {
      return simMovementData;
    }

    if (selectedPeriod === 'Quarterly') {
      // Group by quarters
      const quarterlyData: any[] = [];
      for (let quarter = 0; quarter < 4; quarter++) {
        const quarterMonths = simMovementData.filter(data => {
          const monthIndex = data.fullDate.getMonth();
          return Math.floor(monthIndex / 3) === quarter;
        });

        if (quarterMonths.length > 0) {
          const quarterName = `Q${quarter + 1}`;
          const aggregated = {
            month: quarterName,
            fullDate: quarterMonths[0].fullDate,
            newSims: quarterMonths.reduce((sum, data) => sum + data.newSims, 0),
            cancelled: quarterMonths.reduce((sum, data) => sum + data.cancelled, 0),
            transferred: quarterMonths.reduce((sum, data) => sum + data.transferred, 0),
            totalVolume: quarterMonths.reduce((sum, data) => sum + data.totalVolume, 0),
            netChange: quarterMonths.reduce((sum, data) => sum + data.netChange, 0)
          };
          quarterlyData.push(aggregated);
        }
      }
      return quarterlyData;
    }

    if (selectedPeriod === 'Yearly') {
      // Aggregate all data into a single yearly summary
      const yearlyData = [{
        month: '2024',
        fullDate: simMovementData[0]?.fullDate || new Date(),
        newSims: simMovementData.reduce((sum, data) => sum + data.newSims, 0),
        cancelled: simMovementData.reduce((sum, data) => sum + data.cancelled, 0),
        transferred: simMovementData.reduce((sum, data) => sum + data.transferred, 0),
        totalVolume: simMovementData.reduce((sum, data) => sum + data.totalVolume, 0),
        netChange: simMovementData.reduce((sum, data) => sum + data.netChange, 0)
      }];
      return yearlyData;
    }

    return simMovementData;
  };

  const filteredSimMovementData = getFilteredSimMovementData();

  // Calculate year-to-date totals for the indicators
  const calculateYTDTotals = () => {
    const currentDate = new Date();
    const currentYear = currentDate.getFullYear();
    
    const ytdNewSims = simMovementData
      .filter(data => {
        // Assuming the data is for the current year, sum all months up to current month
        const dataMonth = data.fullDate.getMonth();
        return dataMonth <= currentDate.getMonth();
      })
      .reduce((total, data) => total + data.newSims, 0);
    
    const ytdCancelledSims = simMovementData
      .filter(data => {
        const dataMonth = data.fullDate.getMonth();
        return dataMonth <= currentDate.getMonth();
      })
      .reduce((total, data) => total + data.cancelled, 0);
    
    // Calculate the latest month's values for the change indicators
    const latestData = simMovementData[simMovementData.length - 1];
    const previousData = simMovementData[simMovementData.length - 2];
    
    const newSimsChange = latestData && previousData ? 
      latestData.newSims - previousData.newSims : 0;
    const cancelledSimsChange = latestData && previousData ? 
      latestData.cancelled - previousData.cancelled : 0;
    
    return {
      ytdNewSims,
      ytdCancelledSims,
      newSimsChange,
      cancelledSimsChange,
      currentYear
    };
  };

  const ytdTotals = calculateYTDTotals();

  // Prepare data for the futuristic 3D pie chart
  const pieChartData = [
    { 
      name: 'Cancelled Still Billed', 
      value: Math.round((currentMetrics.totalCancelledSims / (currentMetrics.totalCancelledSims + currentMetrics.totalActiveNotLinked + currentMetrics.totalProviderOnly + currentMetrics.totalTechToolOnly)) * 100), 
      color: '#ef4444',
      glowColor: '#f87171'
    },
    { 
      name: 'Active Not Linked', 
      value: Math.round((currentMetrics.totalActiveNotLinked / (currentMetrics.totalCancelledSims + currentMetrics.totalActiveNotLinked + currentMetrics.totalProviderOnly + currentMetrics.totalTechToolOnly)) * 100), 
      color: '#f59e0b',
      glowColor: '#fbbf24'
    },
    { 
      name: 'Provider Only', 
      value: Math.round((currentMetrics.totalProviderOnly / (currentMetrics.totalCancelledSims + currentMetrics.totalActiveNotLinked + currentMetrics.totalProviderOnly + currentMetrics.totalTechToolOnly)) * 100), 
      color: '#14b8a6',
      glowColor: '#5eead4'
    },
    { 
      name: 'TechTool Only', 
      value: Math.round((currentMetrics.totalTechToolOnly / (currentMetrics.totalCancelledSims + currentMetrics.totalActiveNotLinked + currentMetrics.totalProviderOnly + currentMetrics.totalTechToolOnly)) * 100), 
      color: '#06b6d4',
      glowColor: '#67e8f9'
    }
  ];

  return (
    <div className={`transition-colors duration-300 ${
      isDarkMode 
        ? 'bg-slate-900 cryptix-container dark-mode' 
        : 'bg-slate-50 light-mode'
    } provider-${selectedProvider}`}>
      {/* Cryptix ambient glow */}
      <div className="cryptix-ambient-glow"></div>
      
      <div className="relative z-10 space-y-6">
        
        {/* Header */}
        <div className="relative cryptix-header rounded-xl p-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-gradient-to-br from-teal-400 to-cyan-500 rounded-xl flex items-center justify-center cryptix-logo-glow">
                <BarChart3 className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className={`text-3xl font-bold ${
                  isDarkMode ? 'text-white' : 'text-slate-900'
                }`}>SIM Analytics Dashboard</h1>
                <p className={`${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>Monitor SIM discrepancies and billing optimization</p>
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              {/* User Info Section */}
              <div className={`hidden md:flex flex-col items-end px-4 py-3 rounded-xl backdrop-blur-sm border ${
                isDarkMode 
                  ? 'bg-slate-800/60 border-slate-600/30 shadow-lg shadow-slate-900/20' 
                  : 'bg-white/60 border-slate-200/50 shadow-lg shadow-slate-900/10'
              }`}>
                <div className={`text-sm font-semibold ${
                  isDarkMode ? 'text-white' : 'text-slate-900'
                }`}>
                  {user?.name || 'Admin User'}
                </div>
                <div className={`text-xs ${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>
                  {user ? user.role : 'Admin'} • {user?.email || 'admin@example.com'}
                </div>
                <div className={`text-xs flex items-center gap-2 mt-1 ${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>
                  <div className={`w-2 h-2 rounded-full ring-2 ring-white/20 ${
                    selectedProvider === 'mtn' ? 'bg-yellow-400 shadow-lg shadow-yellow-400/50' :
                    selectedProvider === 'vodacom' ? 'bg-red-400 shadow-lg shadow-red-400/50' :
                    selectedProvider === 'airtel' ? 'bg-red-400 shadow-lg shadow-red-400/50' :
                    selectedProvider === 'telkom' ? 'bg-blue-400 shadow-lg shadow-blue-400/50' :
                    selectedProvider === 'vodafone' ? 'bg-red-500 shadow-lg shadow-red-500/50' :
                    selectedProvider === 'linksfield' ? 'bg-green-500 shadow-lg shadow-green-500/50' :
                    selectedProvider === 'cellc' ? 'bg-purple-500 shadow-lg shadow-purple-500/50' : 'bg-blue-400 shadow-lg shadow-blue-400/50'
                  }`} />
                  <span className="font-medium">{PROVIDER_THEMES[selectedProvider]?.name || selectedProvider} Network</span>
                </div>
              </div>
              
              {/* Action Buttons */}
              <div className="flex gap-2">
              {/* Modern Provider Dropdown */}
              <div className="relative provider-dropdown z-50">
                <button
                  ref={buttonRef}
                  onClick={handleDropdownToggle}
                  disabled={isSwitchingProvider || isLoggingOut}
                  className={`group relative px-4 py-2.5 bg-gradient-to-r from-slate-400/20 to-slate-500/20 hover:from-slate-400/30 hover:to-slate-500/30 ${
                    isDarkMode ? 'text-white' : 'text-black'
                  } rounded-xl text-sm font-medium shadow-lg shadow-slate-500/10 hover:shadow-xl hover:shadow-slate-500/20 transition-all duration-300 flex items-center gap-2 border border-slate-400/20 hover:border-slate-300/40 backdrop-blur-sm disabled:opacity-50 disabled:cursor-not-allowed`}
                >
                  <div className="absolute inset-0 bg-gradient-to-r from-white/5 to-slate-200/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300 rounded-xl"></div>
                  {isSwitchingProvider ? (
                    <RefreshCw className="h-4 w-4 relative z-10 animate-spin" />
                  ) : (
                    <UserCheck className="h-4 w-4 relative z-10" />
                  )}
                  <span className="relative z-10">
                    {isSwitchingProvider ? 'Switching...' : 'Switch Provider'}
                  </span>
                  {!isSwitchingProvider && (
                    <ChevronDown className={`h-4 w-4 relative z-10 transition-transform duration-200 ${
                      isProviderDropdownOpen ? 'rotate-180' : ''
                    }`} />
                  )}
                </button>
              </div>
              
              {/* Portal-based Dropdown Menu */}
              {isProviderDropdownOpen && createPortal(
                <div 
                  className={`provider-dropdown-portal fixed w-56 rounded-xl shadow-2xl border backdrop-blur-xl z-[9999] ${
                    isDarkMode 
                      ? 'bg-slate-800/95 border-slate-600/50' 
                      : 'bg-white/95 border-slate-200/50'
                  }`}
                  style={{ 
                    top: dropdownPosition.top,
                    right: dropdownPosition.right
                  }}
                >
                  <div className="p-2">
                    <div className={`px-3 py-2 text-xs font-medium ${
                      isDarkMode ? 'text-slate-400' : 'text-slate-600'
                    }`}>
                      Current: {PROVIDER_THEMES[selectedProvider]?.name || selectedProvider}
                    </div>
                    <div className="h-px bg-gradient-to-r from-transparent via-slate-500/20 to-transparent my-1"></div>
                    <div className={`px-3 py-1 text-xs font-medium ${
                      isDarkMode ? 'text-slate-400' : 'text-slate-600'
                    }`}>
                      Switch to:
                    </div>
                    {otherProviders.length > 0 ? (
                      otherProviders.map((provider) => {
                        const providerInfo = getProviderInfo(provider);
                        return (
                          <button
                            key={provider}
                            onClick={() => handleSwitchProvider(provider)}
                            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                              isDarkMode 
                                ? 'hover:bg-slate-700/50 text-white' 
                                : 'hover:bg-slate-100/50 text-slate-900'
                            }`}
                          >
                            <div className={`w-3 h-3 rounded-full ring-2 ring-white/20 ${providerInfo.bg} ${providerInfo.shadow}`} />
                            <span className="flex-1 text-left">{PROVIDER_THEMES[provider]?.name || provider}</span>
                            <div className={`text-xs px-2 py-1 rounded-full ${
                              isDarkMode ? 'bg-slate-600/50 text-slate-300' : 'bg-slate-200/50 text-slate-600'
                            }`}>
                              Network
                            </div>
                          </button>
                        );
                      })
                    ) : (
                      <div className={`px-3 py-4 text-center text-sm ${
                        isDarkMode ? 'text-slate-500' : 'text-slate-400'
                      }`}>
                        No other providers available
                      </div>
                    )}
                  </div>
                </div>,
                document.body
              )}
              
              <button
                onClick={handleUseMockData}
                disabled={isSwitchingProvider || isLoggingOut}
                className={`group relative px-4 py-2.5 bg-gradient-to-r from-slate-400/20 to-slate-500/20 hover:from-slate-400/30 hover:to-slate-500/30 ${
                  isDarkMode ? 'text-white' : 'text-black'
                } rounded-xl text-sm font-medium shadow-lg shadow-slate-500/10 hover:shadow-xl hover:shadow-slate-500/20 transition-all duration-300 border border-slate-400/20 hover:border-slate-300/40 backdrop-blur-sm disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                <div className="absolute inset-0 bg-gradient-to-r from-white/5 to-slate-200/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300 rounded-xl"></div>
                <span className="relative z-10">Load Mock Data</span>
              </button>
              <button
                onClick={handleRefresh}
                disabled={isSwitchingProvider || isLoggingOut}
                className={`group relative px-4 py-2.5 bg-gradient-to-r from-slate-400/20 to-slate-500/20 hover:from-slate-400/30 hover:to-slate-500/30 ${
                  isDarkMode ? 'text-white' : 'text-black'
                } rounded-xl text-sm font-medium shadow-lg shadow-slate-500/10 hover:shadow-xl hover:shadow-slate-500/20 transition-all duration-300 flex items-center gap-2 border border-slate-400/20 hover:border-slate-300/40 backdrop-blur-sm disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                <div className="absolute inset-0 bg-gradient-to-r from-white/5 to-slate-200/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300 rounded-xl"></div>
                <RefreshCw className="h-4 w-4 relative z-10 group-hover:rotate-180 transition-transform duration-500" />
                <span className="relative z-10">Refresh</span>
              </button>
              <button
                onClick={handleLogout}
                disabled={isLoggingOut || isSwitchingProvider}
                className={`group relative px-4 py-2.5 bg-gradient-to-r from-slate-400/20 to-slate-500/20 hover:from-slate-400/30 hover:to-slate-500/30 ${
                  isDarkMode ? 'text-white' : 'text-black'
                } rounded-xl text-sm font-medium shadow-lg shadow-slate-500/10 hover:shadow-xl hover:shadow-slate-500/20 transition-all duration-300 flex items-center gap-2 border border-slate-400/20 hover:border-slate-300/40 backdrop-blur-sm disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                <div className="absolute inset-0 bg-gradient-to-r from-white/5 to-slate-200/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300 rounded-xl"></div>
                {isLoggingOut ? (
                  <RefreshCw className="h-4 w-4 relative z-10 animate-spin" />
                ) : (
                  <LogOut className="h-4 w-4 relative z-10" />
                )}
                <span className="relative z-10">
                  {isLoggingOut ? 'Logging out...' : 'Logout'}
                </span>
              </button>
            </div>
            </div>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="relative cryptix-card">
            <div className="cryptix-card-glow"></div>
            <div className="relative z-10 bg-slate-800/90 backdrop-blur-xl rounded-xl p-4 border border-slate-700/50">
              <div className="flex items-center gap-3 text-red-400">
                <AlertTriangle className="h-5 w-5 flex-shrink-0" />
                <div className="flex-1">
                  <p className="text-sm font-medium">{error}</p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Metrics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <div 
            className="relative cryptix-card cryptix-metric-card cursor-pointer group"
            onClick={() => handleCardClick('cancelledSims')}
          >
            <div className="cryptix-card-glow cryptix-metric-glow-danger"></div>
            <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border transition-all duration-300 group-hover:scale-105 group-hover:shadow-xl ${
              isDarkMode 
                ? 'bg-slate-800/90 border-slate-700/50 group-hover:border-red-500/30' 
                : 'bg-white/90 border-slate-200/50 group-hover:border-red-400/30'
            }`}>
              <div className="flex items-center justify-between mb-4">
                <div className={`text-sm font-medium ${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>
                  Cancelled SIMs Still Billed
                </div>
                <div className="p-2 rounded-lg bg-red-500/20 group-hover:bg-red-500/30 transition-colors duration-300">
                  <AlertTriangle className="h-5 w-5 text-red-400" />
                </div>
              </div>
              <div className={`text-3xl font-bold mb-2 ${
                isDarkMode ? 'text-white' : 'text-slate-900'
              }`}>
                {currentMetrics.totalCancelledSims.toLocaleString()}
              </div>
              <p className={`text-sm ${
                isDarkMode ? 'text-slate-500' : 'text-slate-600'
              }`}>SIMs marked as cancelled but still in provider data</p>
              <div className={`text-xs mt-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300 ${
                isDarkMode ? 'text-slate-400' : 'text-slate-600'
              }`}>Click to view details →</div>
            </div>
          </div>

          <div 
            className="relative cryptix-card cryptix-metric-card cursor-pointer group"
            onClick={() => handleCardClick('activeNotLinked')}
          >
            <div className="cryptix-card-glow cryptix-metric-glow-warning"></div>
            <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border transition-all duration-300 group-hover:scale-105 group-hover:shadow-xl ${
              isDarkMode 
                ? 'bg-slate-800/90 border-slate-700/50 group-hover:border-amber-500/30' 
                : 'bg-white/90 border-slate-200/50 group-hover:border-amber-400/30'
            }`}>
              <div className="flex items-center justify-between mb-4">
                <div className={`text-sm font-medium ${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>
                  Active SIMs Not Linked
                </div>
                <div className="p-2 rounded-lg bg-amber-500/20 group-hover:bg-amber-500/30 transition-colors duration-300">
                  <AlertTriangle className="h-5 w-5 text-amber-400" />
                </div>
              </div>
              <div className={`text-3xl font-bold mb-2 ${
                isDarkMode ? 'text-white' : 'text-slate-900'
              }`}>
                {currentMetrics.totalActiveNotLinked.toLocaleString()}
              </div>
              <p className={`text-sm ${
                isDarkMode ? 'text-slate-500' : 'text-slate-600'
              }`}>Active SIMs without customer assignment</p>
              <div className={`text-xs mt-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300 ${
                isDarkMode ? 'text-slate-400' : 'text-slate-600'
              }`}>Click to view details →</div>
            </div>
          </div>

          <div 
            className="relative cryptix-card cryptix-metric-card cursor-pointer group"
            onClick={() => handleCardClick('providerOnly')}
          >
            <div className="cryptix-card-glow cryptix-metric-glow-info"></div>
            <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border transition-all duration-300 group-hover:scale-105 group-hover:shadow-xl ${
              isDarkMode 
                ? 'bg-slate-800/90 border-slate-700/50 group-hover:border-blue-500/30' 
                : 'bg-white/90 border-slate-200/50 group-hover:border-blue-400/30'
            }`}>
              <div className="flex items-center justify-between mb-4">
                <div className={`text-sm font-medium ${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>
                  Provider-Only SIMs
                </div>
                <div className="p-2 rounded-lg bg-blue-500/20 group-hover:bg-blue-500/30 transition-colors duration-300">
                  <CheckCircle className="h-5 w-5 text-blue-400" />
                </div>
              </div>
              <div className={`text-3xl font-bold mb-2 ${
                isDarkMode ? 'text-white' : 'text-slate-900'
              }`}>
                {currentMetrics.totalProviderOnly.toLocaleString()}
              </div>
              <p className={`text-sm ${
                isDarkMode ? 'text-slate-500' : 'text-slate-600'
              }`}>SIMs in provider data but not in TechTool</p>
              <div className={`text-xs mt-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300 ${
                isDarkMode ? 'text-slate-400' : 'text-slate-600'
              }`}>Click to view details →</div>
            </div>
          </div>

          <div className="relative cryptix-card cryptix-metric-card">
            <div className="cryptix-card-glow cryptix-metric-glow-success"></div>
            <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border transition-all duration-300 ${
              isDarkMode 
                ? 'bg-slate-800/90 border-slate-700/50' 
                : 'bg-white/90 border-slate-200/50'
            }`}>
              <div className="flex items-center justify-between mb-4">
                <div className={`text-sm font-medium ${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>
                  Potential Monthly Savings
                </div>
                <div className="p-2 rounded-lg bg-green-500/20">
                  <DollarSign className="h-5 w-5 text-green-400" />
                </div>
              </div>
              <div className={`text-3xl font-bold mb-2 ${
                isDarkMode ? 'text-white' : 'text-slate-900'
              }`}>
                R{currentMetrics.potentialMonthlySavings.toLocaleString()}
              </div>
              <p className={`text-sm ${
                isDarkMode ? 'text-slate-500' : 'text-slate-600'
              }`}>Est. savings from cancelled SIM optimization</p>
              <div className={`text-xs mt-2 ${
                isDarkMode ? 'text-slate-400' : 'text-slate-600'
              }`} style={{ opacity: 0 }}>Aggregate metric</div>
            </div>
          </div>
        </div>

        {/* Enhanced Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-stretch">
          {/* SIM MOVEMENT - Matching App Theme */}
          <div className="relative cryptix-card flex">
            <div className="cryptix-card-glow"></div>
            <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border cryptix-chart-container flex-1 flex flex-col ${
              isDarkMode 
                ? 'bg-slate-800/95 border-slate-700/50' 
                : 'bg-white/95 border-slate-200/50'
            }`}>
              {/* Header with Title and Current Values */}
              <div className="flex items-start justify-between mb-8">
                <div>
                  <h3 className={`text-xl font-bold ${
                    isDarkMode ? 'text-white' : 'text-slate-900'
                  }`}>
                    SIM Movement
                  </h3>
                </div>
                
                {/* Current Values Display */}
                <div className="text-right">
                  <div className="flex items-center gap-8">
                    <div className="relative group">
                      <div className={`text-sm font-medium ${
                        isDarkMode ? 'text-slate-400' : 'text-slate-600'
                      }`}>New SIMs</div>
                      <div className={`text-2xl font-bold ${
                        isDarkMode ? 'text-white' : 'text-slate-900'
                      }`}>
                        {ytdTotals.ytdNewSims} <span className={`text-lg font-normal ${
                          ytdTotals.newSimsChange >= 0 ? 'text-green-400' : 'text-red-400'
                        }`}>
                          {ytdTotals.newSimsChange >= 0 ? '+' : ''}{ytdTotals.newSimsChange}
                        </span>
                      </div>
                      {/* Tooltip */}
                      <div className={`absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-200 pointer-events-none whitespace-nowrap z-50 ${
                        isDarkMode 
                          ? 'bg-slate-700 text-white border border-slate-600' 
                          : 'bg-white text-slate-900 border border-slate-200 shadow-lg'
                      }`}>
                        Year-to-Date New SIMs for {ytdTotals.currentYear}
                        <div className={`absolute top-full left-1/2 transform -translate-x-1/2 w-0 h-0 border-l-4 border-r-4 border-transparent ${
                          isDarkMode ? 'border-t-slate-700' : 'border-t-white'
                        }`}></div>
                      </div>
                    </div>
                    <div className="relative group">
                      <div className={`text-sm font-medium ${
                        isDarkMode ? 'text-slate-400' : 'text-slate-600'
                      }`}>Cancelled SIMs</div>
                      <div className={`text-2xl font-bold ${
                        isDarkMode ? 'text-white' : 'text-slate-900'
                      }`}>
                        {ytdTotals.ytdCancelledSims} <span className={`text-lg font-normal ${
                          ytdTotals.cancelledSimsChange >= 0 ? 'text-red-400' : 'text-green-400'
                        }`}>
                          {ytdTotals.cancelledSimsChange >= 0 ? '+' : ''}{ytdTotals.cancelledSimsChange}
                        </span>
                      </div>
                      {/* Tooltip */}
                      <div className={`absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-200 pointer-events-none whitespace-nowrap z-50 ${
                        isDarkMode 
                          ? 'bg-slate-700 text-white border border-slate-600' 
                          : 'bg-white text-slate-900 border border-slate-200 shadow-lg'
                      }`}>
                        Year-to-Date Cancelled SIMs for {ytdTotals.currentYear}
                        <div className={`absolute top-full left-1/2 transform -translate-x-1/2 w-0 h-0 border-l-4 border-r-4 border-transparent ${
                          isDarkMode ? 'border-t-slate-700' : 'border-t-white'
                        }`}></div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Period Selector */}
              <div className="flex justify-end mb-8">
                <div className={`flex rounded-lg p-1 ${
                  isDarkMode ? 'bg-slate-700/50' : 'bg-slate-100'
                }`}>
                  {(['Monthly', 'Quarterly', 'Yearly'] as const).map((period) => (
                    <button
                      key={period}
                      onClick={() => handlePeriodSelection(period)}
                      className={`px-4 py-2 text-sm font-medium rounded-lg transition-all duration-300 ${
                        period === selectedPeriod
                          ? `${isDarkMode ? 'bg-slate-600 text-white shadow-lg' : 'bg-white text-slate-900 shadow-sm'}`
                          : `${isDarkMode ? 'text-slate-300 hover:text-white hover:bg-slate-600/50' : 'text-slate-600 hover:text-slate-900 hover:bg-white/50'}`
                      }`}
                    >
                      {period}
                    </button>
                  ))}
                </div>
              </div>

              {/* Chart Container with Enhanced Design */}
              <ResponsiveContainer width="100%" height={350}>
                <AreaChart data={filteredSimMovementData} margin={{ top: 20, right: 20, left: 20, bottom: 80 }}>
                  <defs>
                    {/* Enhanced gradients for flowing areas */}
                    <linearGradient id="totalActivityGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#fbbf24" stopOpacity={0.4}/>
                      <stop offset="100%" stopColor="#fbbf24" stopOpacity={0.05}/>
                    </linearGradient>
                    
                    <linearGradient id="newSimsGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#22c55e" stopOpacity={0.6}/>
                      <stop offset="100%" stopColor="#22c55e" stopOpacity={0.1}/>
                    </linearGradient>
                    
                    <linearGradient id="cancelledGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#ef4444" stopOpacity={0.5}/>
                      <stop offset="100%" stopColor="#ef4444" stopOpacity={0.08}/>
                    </linearGradient>
                  </defs>
                  
                  {/* Minimal grid lines */}
                  <CartesianGrid 
                    strokeDasharray="1 1" 
                    stroke={isDarkMode ? "rgba(148, 163, 184, 0.1)" : "rgba(148, 163, 184, 0.2)"} 
                    horizontal={true}
                    vertical={false}
                  />
                  
                  {/* Clean X-axis */}
                  <XAxis 
                    dataKey="month" 
                    axisLine={false}
                    tickLine={false}
                    tick={{ 
                      fill: isDarkMode ? 'rgba(148, 163, 184, 0.7)' : 'rgba(100, 116, 139, 0.7)', 
                      fontSize: 12,
                      fontWeight: 400
                    }}
                    dy={10}
                  />
                  
                  {/* Clean Y-axis */}
                  <YAxis 
                    axisLine={false}
                    tickLine={false}
                    tick={{ 
                      fill: isDarkMode ? 'rgba(148, 163, 184, 0.7)' : 'rgba(100, 116, 139, 0.7)', 
                      fontSize: 11,
                      fontWeight: 400
                    }}
                    dx={-10}
                    domain={[0, 'dataMax + 100']}
                  />
                  
                  {/* Enhanced tooltip */}
                  <Tooltip 
                    content={({ active, payload, label }) => {
                      if (active && payload && payload.length) {
                        const getTooltipTitle = () => {
                          if (selectedPeriod === 'Yearly') return `${label}`;
                          if (selectedPeriod === 'Quarterly') return `${label} 2024`;
                          return `${label} 2024`;
                        };

                        return (
                          <div className={`rounded-2xl p-4 shadow-2xl border backdrop-blur-xl ${
                            isDarkMode 
                              ? 'bg-slate-900/90 border-slate-700/30 text-white' 
                              : 'bg-white/90 border-slate-200/30 text-slate-900'
                          }`}>
                            <p className="font-semibold mb-3 text-sm opacity-80">{getTooltipTitle()}</p>
                            <div className="space-y-2">
                              {payload.map((entry: any, index: number) => (
                                <div key={index} className="flex items-center justify-between gap-4">
                                  <div className="flex items-center gap-2">
                                    <div 
                                      className="w-3 h-3 rounded-full"
                                      style={{ 
                                        backgroundColor: entry.color,
                                        boxShadow: `0 0 8px ${entry.color}60`
                                      }}
                                    />
                                    <span className="text-xs font-medium">{entry.name}</span>
                                  </div>
                                  <span className="text-xs font-bold">{entry.value?.toLocaleString()}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        );
                      }
                      return null;
                    }}
                  />
                  
                  {/* Total Activity as flowing background area */}
                  {!hiddenSimMovementDataKeys.includes('totalVolume') && (
                    <Area
                      type="basis"
                      dataKey="totalVolume"
                      stroke="#fbbf24"
                      strokeWidth={hoveredSimMovementDataKey === 'totalVolume' ? 5 : 3}
                      fill="url(#totalActivityGradient)"
                      name="Total Activity"
                      connectNulls={true}
                      dot={{ r: 4, fill: '#fbbf24', strokeWidth: 2, stroke: '#ffffff' }}
                      activeDot={{ 
                        r: 6, 
                        fill: '#fbbf24', 
                        strokeWidth: 3, 
                        stroke: '#ffffff',
                        style: { 
                          filter: 'drop-shadow(0 0 12px #fbbf2460)',
                          cursor: 'pointer'
                        }
                      }}
                      style={{
                        filter: hoveredSimMovementDataKey === 'totalVolume' 
                          ? 'drop-shadow(0 0 20px #fbbf24) drop-shadow(0 0 40px #fbbf2480)'
                          : hoveredSimMovementDataKey && hoveredSimMovementDataKey !== 'totalVolume'
                          ? 'opacity(0.3)'
                          : 'none',
                        transition: 'all 0.3s ease-in-out',
                        transform: hoveredSimMovementDataKey === 'totalVolume' ? 'translateZ(10px)' : 'translateZ(0px)'
                      }}
                      onMouseEnter={() => handleSimMovementLegendHover('totalVolume')}
                      onMouseLeave={() => handleSimMovementLegendHover(null)}
                    />
                  )}
                  
                  {/* New SIMs as smooth flowing area */}
                  {!hiddenSimMovementDataKeys.includes('newSims') && (
                    <Area
                      type="basis"
                      dataKey="newSims"
                      stroke="#22c55e"
                      strokeWidth={hoveredSimMovementDataKey === 'newSims' ? 5 : 3}
                      fill="url(#newSimsGradient)"
                      name="New SIMs"
                      connectNulls={true}
                      dot={{ r: 4, fill: '#22c55e', strokeWidth: 2, stroke: '#ffffff' }}
                      activeDot={{ 
                        r: 6, 
                        fill: '#22c55e', 
                        strokeWidth: 3, 
                        stroke: '#ffffff',
                        style: { 
                          filter: 'drop-shadow(0 0 12px #22c55e60)',
                          cursor: 'pointer'
                        }
                      }}
                      style={{
                        filter: hoveredSimMovementDataKey === 'newSims' 
                          ? 'drop-shadow(0 0 20px #22c55e) drop-shadow(0 0 40px #22c55e80)'
                          : hoveredSimMovementDataKey && hoveredSimMovementDataKey !== 'newSims'
                          ? 'opacity(0.3)'
                          : 'none',
                        transition: 'all 0.3s ease-in-out',
                        transform: hoveredSimMovementDataKey === 'newSims' ? 'translateZ(10px)' : 'translateZ(0px)'
                      }}
                      onMouseEnter={() => handleSimMovementLegendHover('newSims')}
                      onMouseLeave={() => handleSimMovementLegendHover(null)}
                    />
                  )}
                  
                  {/* Cancelled SIMs as smooth flowing area */}
                  {!hiddenSimMovementDataKeys.includes('cancelled') && (
                    <Area
                      type="basis"
                      dataKey="cancelled"
                      stroke="#ef4444"
                      strokeWidth={hoveredSimMovementDataKey === 'cancelled' ? 5 : 3}
                      fill="url(#cancelledGradient)"
                      name="Cancelled SIMs"
                      connectNulls={true}
                      dot={{ r: 4, fill: '#ef4444', strokeWidth: 2, stroke: '#ffffff' }}
                      activeDot={{ 
                        r: 6, 
                        fill: '#ef4444', 
                        strokeWidth: 3, 
                        stroke: '#ffffff',
                        style: { 
                          filter: 'drop-shadow(0 0 12px #ef444460)',
                          cursor: 'pointer'
                        }
                      }}
                      style={{
                        filter: hoveredSimMovementDataKey === 'cancelled' 
                          ? 'drop-shadow(0 0 20px #ef4444) drop-shadow(0 0 40px #ef444480)'
                          : hoveredSimMovementDataKey && hoveredSimMovementDataKey !== 'cancelled'
                          ? 'opacity(0.3)'
                          : 'none',
                        transition: 'all 0.3s ease-in-out',
                        transform: hoveredSimMovementDataKey === 'cancelled' ? 'translateZ(10px)' : 'translateZ(0px)'
                      }}
                      onMouseEnter={() => handleSimMovementLegendHover('cancelled')}
                      onMouseLeave={() => handleSimMovementLegendHover(null)}
                    />
                  )}
                </AreaChart>
              </ResponsiveContainer>

              {/* Interactive Bottom Legend */}
              <div className="flex items-center justify-center gap-8 mt-6">
                <div 
                  className={`flex items-center gap-2 cursor-pointer transition-all duration-300 px-3 py-2 rounded-lg hover:bg-opacity-10 ${
                    hiddenSimMovementDataKeys.includes('newSims') 
                      ? 'opacity-50 hover:bg-green-400' 
                      : hoveredSimMovementDataKey === 'newSims'
                      ? 'opacity-100 hover:bg-green-400 scale-105'
                      : 'opacity-100 hover:bg-green-400'
                  }`}
                  onClick={() => handleSimMovementLegendClick('newSims')}
                  onMouseEnter={() => handleSimMovementLegendHover('newSims')}
                  onMouseLeave={() => handleSimMovementLegendHover(null)}
                >
                  <div className={`w-3 h-3 rounded-full transition-all duration-300 ${
                    hiddenSimMovementDataKeys.includes('newSims') 
                      ? 'bg-gray-400 ring-2 ring-gray-400/30' 
                      : hoveredSimMovementDataKey === 'newSims'
                      ? 'bg-green-400 ring-2 ring-green-400/60 shadow-xl shadow-green-400/70 scale-125'
                      : 'bg-green-400 ring-2 ring-green-400/30 shadow-lg shadow-green-400/50'
                  }`}></div>
                  <span className={`text-sm font-medium transition-all duration-300 ${
                    hiddenSimMovementDataKeys.includes('newSims')
                      ? isDarkMode ? 'text-slate-500' : 'text-slate-400'
                      : hoveredSimMovementDataKey === 'newSims'
                      ? isDarkMode ? 'text-white font-bold' : 'text-slate-900 font-bold'
                      : isDarkMode ? 'text-slate-300' : 'text-slate-700'
                  }`}>New SIMs</span>
                </div>
                <div 
                  className={`flex items-center gap-2 cursor-pointer transition-all duration-300 px-3 py-2 rounded-lg hover:bg-opacity-10 ${
                    hiddenSimMovementDataKeys.includes('cancelled') 
                      ? 'opacity-50 hover:bg-red-400' 
                      : hoveredSimMovementDataKey === 'cancelled'
                      ? 'opacity-100 hover:bg-red-400 scale-105'
                      : 'opacity-100 hover:bg-red-400'
                  }`}
                  onClick={() => handleSimMovementLegendClick('cancelled')}
                  onMouseEnter={() => handleSimMovementLegendHover('cancelled')}
                  onMouseLeave={() => handleSimMovementLegendHover(null)}
                >
                  <div className={`w-3 h-3 rounded-full transition-all duration-300 ${
                    hiddenSimMovementDataKeys.includes('cancelled') 
                      ? 'bg-gray-400 ring-2 ring-gray-400/30' 
                      : hoveredSimMovementDataKey === 'cancelled'
                      ? 'bg-red-400 ring-2 ring-red-400/60 shadow-xl shadow-red-400/70 scale-125'
                      : 'bg-red-400 ring-2 ring-red-400/30 shadow-lg shadow-red-400/50'
                  }`}></div>
                  <span className={`text-sm font-medium transition-all duration-300 ${
                    hiddenSimMovementDataKeys.includes('cancelled')
                      ? isDarkMode ? 'text-slate-500' : 'text-slate-400'
                      : hoveredSimMovementDataKey === 'cancelled'
                      ? isDarkMode ? 'text-white font-bold' : 'text-slate-900 font-bold'
                      : isDarkMode ? 'text-slate-300' : 'text-slate-700'
                  }`}>Cancelled SIMs</span>
                </div>
                <div 
                  className={`flex items-center gap-2 cursor-pointer transition-all duration-300 px-3 py-2 rounded-lg hover:bg-opacity-10 ${
                    hiddenSimMovementDataKeys.includes('totalVolume') 
                      ? 'opacity-50 hover:bg-yellow-400' 
                      : hoveredSimMovementDataKey === 'totalVolume'
                      ? 'opacity-100 hover:bg-yellow-400 scale-105'
                      : 'opacity-100 hover:bg-yellow-400'
                  }`}
                  onClick={() => handleSimMovementLegendClick('totalVolume')}
                  onMouseEnter={() => handleSimMovementLegendHover('totalVolume')}
                  onMouseLeave={() => handleSimMovementLegendHover(null)}
                >
                  <div className={`w-3 h-3 rounded-full transition-all duration-300 ${
                    hiddenSimMovementDataKeys.includes('totalVolume') 
                      ? 'bg-gray-400 ring-2 ring-gray-400/30' 
                      : hoveredSimMovementDataKey === 'totalVolume'
                      ? 'bg-yellow-400 ring-2 ring-yellow-400/60 shadow-xl shadow-yellow-400/70 scale-125'
                      : 'bg-yellow-400 ring-2 ring-yellow-400/30 shadow-lg shadow-yellow-400/50'
                  }`}></div>
                  <span className={`text-sm font-medium transition-all duration-300 ${
                    hiddenSimMovementDataKeys.includes('totalVolume')
                      ? isDarkMode ? 'text-slate-500' : 'text-slate-400'
                      : hoveredSimMovementDataKey === 'totalVolume'
                      ? isDarkMode ? 'text-white font-bold' : 'text-slate-900 font-bold'
                      : isDarkMode ? 'text-slate-300' : 'text-slate-700'
                  }`}>Total Activity</span>
                </div>
              </div>
            </div>
          </div>

          {/* SIM Status Distribution Pie Chart */}
          <div className="relative cryptix-card flex">
            <div className="cryptix-card-glow"></div>
            <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border cryptix-chart-container flex-1 flex flex-col ${
              isDarkMode 
                ? 'bg-slate-800/90 border-slate-700/50' 
                : 'bg-white/90 border-slate-200/50'
            }`}>
              {/* Header with Title */}
              <div className="flex items-center justify-between mb-6">
                <h3 className={`text-xl font-bold ${
                  isDarkMode ? 'text-white' : 'text-slate-900'
                }`}>SIM Status Distribution</h3>
              </div>
              
              {/* Chart container that grows to fill available space */}
              <div className="flex-1 flex justify-center items-center">
                <div className="w-full h-full">
                  <HybridPieChart 
                    data={pieChartData} 
                    height={450}
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Monthly Savings Trend Area Chart */}
          <div className="relative cryptix-card">
            <div className="cryptix-card-glow"></div>
            <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border cryptix-chart-container ${
              isDarkMode 
                ? 'bg-slate-800/90 border-slate-700/50' 
                : 'bg-white/90 border-slate-200/50'
            }`}>
              <h3 className={`text-xl font-bold mb-4 ${
                isDarkMode ? 'text-white' : 'text-slate-900'
              }`}>Potential Monthly Savings Trend</h3>
              <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={currentMetrics.monthlyTrend}>
                  <CartesianGrid 
                    strokeDasharray="3 3" 
                    stroke={isDarkMode ? "rgba(148, 163, 184, 0.1)" : "rgba(148, 163, 184, 0.3)"} 
                  />
                  <XAxis 
                    dataKey="month" 
                    tickFormatter={(value) => new Date(value).toLocaleDateString('en-US', { month: 'short' })}
                    tick={{ fill: isDarkMode ? 'rgb(148 163 184)' : 'rgb(100 116 139)' }}
                  />
                  <YAxis 
                    tickFormatter={(value) => `R${value.toLocaleString()}`} 
                    tick={{ fill: isDarkMode ? 'rgb(148 163 184)' : 'rgb(100 116 139)' }}
                  />
                  <Tooltip 
                    formatter={(value: number) => [`R${value.toLocaleString()}`, 'Potential Savings']}
                    labelFormatter={(value) => new Date(value).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}
                    contentStyle={{ 
                      backgroundColor: isDarkMode ? 'rgba(30, 41, 59, 0.9)' : 'rgba(255, 255, 255, 0.95)', 
                      border: isDarkMode ? '1px solid rgba(148, 163, 184, 0.2)' : '1px solid rgba(148, 163, 184, 0.3)',
                      borderRadius: '8px',
                      color: isDarkMode ? 'white' : 'rgb(15 23 42)'
                    }}
                  />
                  <Area 
                    type="monotone" 
                    dataKey="savings" 
                    stroke="#22c55e" 
                    fill="#22c55e" 
                    fillOpacity={0.3}
                    name="Potential Savings"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Comparison Bar Chart */}
          <div className="relative cryptix-card">
            <div className="cryptix-card-glow"></div>
            <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border cryptix-chart-container ${
              isDarkMode 
                ? 'bg-slate-800/90 border-slate-700/50' 
                : 'bg-white/90 border-slate-200/50'
            }`}>
              <h3 className={`text-xl font-bold mb-4 ${
                isDarkMode ? 'text-white' : 'text-slate-900'
              }`}>Issue Comparison</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart
                  data={[
                    { category: 'Cancelled\nStill Billed', value: currentMetrics.totalCancelledSims, color: '#ef4444' },
                    { category: 'Active\nNot Linked', value: currentMetrics.totalActiveNotLinked, color: '#f59e0b' },
                    { category: 'Provider\nOnly', value: currentMetrics.totalProviderOnly, color: '#14b8a6' },
                    { category: 'TechTool\nOnly', value: currentMetrics.totalTechToolOnly, color: '#06b6d4' }
                  ]}
                  margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
                >
                  <CartesianGrid 
                    strokeDasharray="3 3" 
                    stroke={isDarkMode ? "rgba(148, 163, 184, 0.1)" : "rgba(148, 163, 184, 0.3)"} 
                  />
                  <XAxis 
                    dataKey="category" 
                    tick={{ fill: isDarkMode ? 'rgb(148 163 184)' : 'rgb(100 116 139)' }} 
                  />
                  <YAxis tick={{ fill: isDarkMode ? 'rgb(148 163 184)' : 'rgb(100 116 139)' }} />
                  <Tooltip 
                    formatter={(value: number) => value.toLocaleString()} 
                    contentStyle={{ 
                      backgroundColor: isDarkMode ? 'rgba(30, 41, 59, 0.9)' : 'rgba(255, 255, 255, 0.95)', 
                      border: isDarkMode ? '1px solid rgba(148, 163, 184, 0.2)' : '1px solid rgba(148, 163, 184, 0.3)',
                      borderRadius: '8px',
                      color: isDarkMode ? 'white' : 'rgb(15 23 42)'
                    }}
                  />
                  <Bar dataKey="value" fill="#14b8a6" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Last Import Info */}
        <div className="relative cryptix-card">
          <div className="cryptix-card-glow"></div>
          <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border ${
            isDarkMode 
              ? 'bg-slate-800/90 border-slate-700/50' 
              : 'bg-white/90 border-slate-200/50'
          }`}>
            <h3 className={`text-xl font-bold mb-4 ${
              isDarkMode ? 'text-white' : 'text-slate-900'
            }`}>System Status</h3>
            <div className="flex items-center justify-between">
              <div>
                <p className={`text-sm ${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>Last Data Import</p>
                <p className={`text-lg font-semibold ${
                  isDarkMode ? 'text-white' : 'text-slate-900'
                }`}>
                  {currentMetrics.lastImportDate 
                    ? new Date(currentMetrics.lastImportDate).toLocaleDateString('en-US', {
                        year: 'numeric',
                        month: 'short',
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                      })
                    : 'No imports yet'
                  }
                </p>
              </div>
              <div className="text-right">
                <p className={`text-sm ${
                  isDarkMode ? 'text-slate-400' : 'text-slate-600'
                }`}>Data Freshness</p>
                <p className="text-lg font-semibold text-green-400">Current</p>
              </div>
            </div>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="relative cryptix-card">
          <div className="cryptix-card-glow"></div>
          <div className={`relative z-10 backdrop-blur-xl rounded-xl p-6 border ${
            isDarkMode 
              ? 'bg-slate-800/90 border-slate-700/50' 
              : 'bg-white/90 border-slate-200/50'
          }`}>
            <div className="flex items-center justify-between mb-6">
              <h3 className={`text-xl font-bold ${
                isDarkMode ? 'text-white' : 'text-slate-900'
              }`}>Recent Activity</h3>
              <div className={`flex items-center gap-2 px-3 py-1.5 rounded-lg ${
                isDarkMode ? 'bg-slate-700/50' : 'bg-slate-100/50'
              }`}>
                <div className={`w-2 h-2 rounded-full ${getProviderInfo(selectedProvider).bg}`} />
                <span className={`text-sm font-medium ${
                  isDarkMode ? 'text-slate-300' : 'text-slate-700'
                }`}>
                  {PROVIDER_THEMES[selectedProvider]?.name || selectedProvider}
                </span>
              </div>
            </div>
            
            <div className="space-y-4">
              {getCurrentProviderActivities().length > 0 ? (
                getCurrentProviderActivities().map((activity, index) => (
                  <div key={index} className={`flex items-start space-x-4 p-4 rounded-lg transition-colors ${
                    isDarkMode 
                      ? 'bg-slate-700/30 hover:bg-slate-700/50' 
                      : 'bg-slate-100/50 hover:bg-slate-100/80'
                  }`}>
                    <div className="flex-shrink-0">
                      <div className={`p-2 rounded-lg ${
                        activity.type === 'import' ? 'bg-blue-500/20' :
                        activity.type === 'analysis' ? 'bg-teal-500/20' :
                        activity.type === 'billing' ? 'bg-green-500/20' :
                        activity.type === 'optimization' ? 'bg-purple-500/20' : 'bg-teal-500/20'
                      }`}>
                        {activity.type === 'import' ? (
                          <BarChart3 className={`h-5 w-5 ${
                            activity.type === 'import' ? 'text-blue-400' :
                            activity.type === 'analysis' ? 'text-teal-400' :
                            activity.type === 'billing' ? 'text-green-400' :
                            activity.type === 'optimization' ? 'text-purple-400' : 'text-teal-400'
                          }`} />
                        ) : activity.type === 'analysis' ? (
                          <CheckCircle className="h-5 w-5 text-teal-400" />
                        ) : activity.type === 'billing' ? (
                          <DollarSign className="h-5 w-5 text-green-400" />
                        ) : activity.type === 'optimization' ? (
                          <TrendingUp className="h-5 w-5 text-purple-400" />
                        ) : (
                          <CheckCircle className="h-5 w-5 text-teal-400" />
                        )}
                      </div>
                    </div>
                    
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <p className={`text-sm font-medium truncate ${
                          isDarkMode ? 'text-white' : 'text-slate-900'
                        }`}>
                          {activity.message}
                        </p>
                        <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                          activity.status === 'completed' ? 'bg-green-500/20 text-green-400' :
                          activity.status === 'pending' ? 'bg-yellow-500/20 text-yellow-400' :
                          activity.status === 'failed' ? 'bg-red-500/20 text-red-400' : 'bg-green-500/20 text-green-400'
                        }`}>
                          {activity.status}
                        </span>
                      </div>
                      
                      <div className={`mt-1 flex items-center text-xs ${
                        isDarkMode ? 'text-slate-400' : 'text-slate-600'
                      }`}>
                        <span>
                          {activity.timestamp.toLocaleDateString('en-US', {
                            month: 'short',
                            day: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit'
                          })}
                        </span>
                      </div>
                      
                      <div className={`mt-2 text-xs space-x-4 ${
                        isDarkMode ? 'text-slate-500' : 'text-slate-600'
                      }`}>
                        {activity.records && (
                          <span>Records: {activity.records.toLocaleString()}</span>
                        )}
                        {activity.discrepancies && (
                          <span>Discrepancies: {activity.discrepancies.toLocaleString()}</span>
                        )}
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <div className={`text-center py-8 ${
                  isDarkMode ? 'text-slate-500' : 'text-slate-400'
                }`}>
                  <BarChart3 className="h-12 w-12 mx-auto mb-3 opacity-50" />
                  <p className="text-sm font-medium">No recent activity for {PROVIDER_THEMES[selectedProvider]?.name || selectedProvider}</p>
                  <p className="text-xs mt-1">Activity will appear here as data is imported and analyzed</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
