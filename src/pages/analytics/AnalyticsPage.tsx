import React, { useState } from 'react';
import { 
  TrendingUp, 
  Download
} from 'lucide-react';
import { 
  AreaChart, 
  Area, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer
} from 'recharts';
import { useTheme } from '../../contexts/ThemeContext';
import HybridPieChart from '../../components/charts/HybridPieChart';

// Mock analytics data
const monthlyTrends = [
  { month: 'Jul 2024', cancelledSims: 198, activeNotLinked: 145, savings: 11880 },
  { month: 'Aug 2024', cancelledSims: 215, activeNotLinked: 152, savings: 12900 },
  { month: 'Sep 2024', cancelledSims: 234, activeNotLinked: 148, savings: 14040 },
  { month: 'Oct 2024', cancelledSims: 256, activeNotLinked: 156, savings: 15360 },
  { month: 'Nov 2024', cancelledSims: 241, activeNotLinked: 162, savings: 14460 },
  { month: 'Dec 2024', cancelledSims: 247, activeNotLinked: 156, savings: 14820 },
];

const providerBreakdown = [
  { name: 'MTN', value: 60, color: '#ffd700', label: 'MTN', glowColor: '#ffd700' },
  { name: 'Vodacom', value: 40, color: '#dc2626', label: 'Vodacom', glowColor: '#dc2626' },
];

const issueCategories = [
  { category: 'Cancelled Still Billed', count: 247, percentage: 45 },
  { category: 'Active Not Linked', count: 156, percentage: 28 },
  { category: 'Provider Only', count: 89, percentage: 16 },
  { category: 'TechTool Only', count: 60, percentage: 11 },
];

const AnalyticsPage: React.FC = () => {
  const { isDarkMode, selectedProvider } = useTheme();
  const [dateRange, setDateRange] = useState('6months');
  const [selectedMetric, setSelectedMetric] = useState('cancelledSims');

  const dateRangeOptions = [
    { value: '1month', label: 'Last Month' },
    { value: '3months', label: 'Last 3 Months' },
    { value: '6months', label: 'Last 6 Months' },
    { value: '1year', label: 'Last Year' },
  ];

  const metricOptions = [
    { value: 'cancelledSims', label: 'Cancelled SIMs', color: '#ef4444' },
    { value: 'activeNotLinked', label: 'Active Not Linked', color: '#f59e0b' },
    { value: 'savings', label: 'Potential Savings', color: '#10b981' },
  ];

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
              <TrendingUp className={`w-8 h-8 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
              <div>
                <h1 className={`text-2xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                  Analytics
                </h1>
                <p className={`${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                  Advanced analytics and trend analysis
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-3">
              <select
                value={dateRange}
                onChange={(e) => setDateRange(e.target.value)}
                className={`px-3 py-2 border rounded-lg text-sm ${
                  isDarkMode 
                    ? 'bg-slate-700 border-slate-600 text-white' 
                    : 'bg-white border-slate-300 text-slate-900'
                } focus:ring-2 focus:ring-teal-500 focus:border-teal-500`}
              >
                {dateRangeOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
              
              <button className={`flex items-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                isDarkMode
                  ? 'bg-teal-600 hover:bg-teal-700 text-white'
                  : 'bg-teal-600 hover:bg-teal-700 text-white'
              }`}>
                <Download className="w-4 h-4" />
                <span>Export</span>
              </button>
            </div>
          </div>
        </div>

        {/* Main Analytics Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Trends Chart */}
          <div className={`lg:col-span-2 cryptix-card rounded-xl p-6 ${
            isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
          } backdrop-blur-sm border ${
            isDarkMode ? 'border-slate-700' : 'border-slate-200'
          }`}>
            <div className="flex items-center justify-between mb-6">
              <h2 className={`text-lg font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Monthly Trends
              </h2>
              <div className="flex space-x-2">
                {metricOptions.map((metric) => (
                  <button
                    key={metric.value}
                    onClick={() => setSelectedMetric(metric.value)}
                    className={`px-3 py-1 rounded-full text-xs font-medium transition-colors ${
                      selectedMetric === metric.value
                        ? 'bg-teal-100 text-teal-800 dark:bg-teal-900 dark:text-teal-200'
                        : isDarkMode
                          ? 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                          : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                    }`}
                  >
                    {metric.label}
                  </button>
                ))}
              </div>
            </div>
            
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={monthlyTrends}>
                  <CartesianGrid strokeDasharray="3 3" stroke={isDarkMode ? '#374151' : '#e5e7eb'} />
                  <XAxis 
                    dataKey="month" 
                    stroke={isDarkMode ? '#9ca3af' : '#6b7280'}
                    fontSize={12}
                  />
                  <YAxis stroke={isDarkMode ? '#9ca3af' : '#6b7280'} fontSize={12} />
                  <Tooltip 
                    contentStyle={{
                      backgroundColor: isDarkMode ? '#1f2937' : '#ffffff',
                      border: `1px solid ${isDarkMode ? '#374151' : '#e5e7eb'}`,
                      borderRadius: '8px',
                      color: isDarkMode ? '#f3f4f6' : '#111827'
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey={selectedMetric}
                    stroke={metricOptions.find(m => m.value === selectedMetric)?.color}
                    fill={metricOptions.find(m => m.value === selectedMetric)?.color}
                    fillOpacity={0.3}
                    strokeWidth={2}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Provider Breakdown */}
          <div className={`cryptix-card rounded-xl p-6 ${
            isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
          } backdrop-blur-sm border ${
            isDarkMode ? 'border-slate-700' : 'border-slate-200'
          }`}>
            <div className="flex items-center justify-between mb-6">
              <h2 className={`text-lg font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Provider Breakdown
              </h2>
            </div>
            
            <div className="h-48 mb-4">
              <HybridPieChart data={providerBreakdown} height={192} />
            </div>
            
            <div className="space-y-2">
              {providerBreakdown.map((provider) => (
                <div key={provider.name} className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <div 
                      className="w-3 h-3 rounded-full" 
                      style={{ backgroundColor: provider.color }}
                    />
                    <span className={`text-sm ${isDarkMode ? 'text-slate-300' : 'text-slate-700'}`}>
                      {provider.name}
                    </span>
                  </div>
                  <span className={`text-sm font-medium ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                    {provider.value}%
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Issue Categories */}
        <div className={`cryptix-card rounded-xl p-6 ${
          isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
        } backdrop-blur-sm border ${
          isDarkMode ? 'border-slate-700' : 'border-slate-200'
        }`}>
          <h2 className={`text-lg font-semibold mb-6 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
            Issue Categories Analysis
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {issueCategories.map((category) => (
              <div key={category.category} className={`p-4 rounded-lg ${
                isDarkMode ? 'bg-slate-700/50' : 'bg-slate-50'
              }`}>
                <div className="flex items-center justify-between mb-2">
                  <h3 className={`text-sm font-medium ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                    {category.category}
                  </h3>
                  <span className={`text-xs ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                    {category.percentage}%
                  </span>
                </div>
                
                <div className={`w-full bg-gray-200 rounded-full h-2 mb-2 ${
                  isDarkMode ? 'bg-slate-600' : 'bg-slate-200'
                }`}>
                  <div 
                    className="bg-teal-600 h-2 rounded-full transition-all duration-300" 
                    style={{ width: `${category.percentage}%` }}
                  />
                </div>
                
                <p className={`text-lg font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                  {category.count.toLocaleString()}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Detailed Metrics */}
        <div className={`cryptix-card rounded-xl p-6 ${
          isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
        } backdrop-blur-sm border ${
          isDarkMode ? 'border-slate-700' : 'border-slate-200'
        }`}>
          <h2 className={`text-lg font-semibold mb-6 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
            Detailed Metrics Comparison
          </h2>
          
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={monthlyTrends}>
                <CartesianGrid strokeDasharray="3 3" stroke={isDarkMode ? '#374151' : '#e5e7eb'} />
                <XAxis 
                  dataKey="month" 
                  stroke={isDarkMode ? '#9ca3af' : '#6b7280'}
                  fontSize={12}
                />
                <YAxis stroke={isDarkMode ? '#9ca3af' : '#6b7280'} fontSize={12} />
                <Tooltip 
                  contentStyle={{
                    backgroundColor: isDarkMode ? '#1f2937' : '#ffffff',
                    border: `1px solid ${isDarkMode ? '#374151' : '#e5e7eb'}`,
                    borderRadius: '8px',
                    color: isDarkMode ? '#f3f4f6' : '#111827'
                  }}
                />
                <Bar dataKey="cancelledSims" fill="#ef4444" name="Cancelled SIMs" />
                <Bar dataKey="activeNotLinked" fill="#f59e0b" name="Active Not Linked" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsPage;
