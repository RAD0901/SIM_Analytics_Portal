import React, { useState } from 'react';
import { 
  FileText, 
  Download, 
  Calendar, 
  BarChart3,
  Clock,
  CheckCircle,
  XCircle,
  AlertCircle
} from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';

// Mock data for reports
const mockReports = [
  {
    id: '1',
    name: 'Monthly SIM Analysis Report - December 2024',
    type: 'monthly',
    status: 'completed',
    createdAt: '2024-12-15T10:30:00Z',
    fileSize: '2.4 MB',
    downloadUrl: '#'
  },
  {
    id: '2',
    name: 'Cancelled SIMs Report - November 2024',
    type: 'cancelled',
    status: 'completed',
    createdAt: '2024-11-30T15:45:00Z',
    fileSize: '1.8 MB',
    downloadUrl: '#'
  },
  {
    id: '3',
    name: 'Provider Billing Discrepancies - Q4 2024',
    type: 'discrepancies',
    status: 'processing',
    createdAt: '2024-12-20T09:15:00Z',
    fileSize: null,
    downloadUrl: null
  },
  {
    id: '4',
    name: 'Active SIMs Without Assignment',
    type: 'active',
    status: 'failed',
    createdAt: '2024-12-18T14:20:00Z',
    fileSize: null,
    downloadUrl: null
  }
];

const ReportsPage: React.FC = () => {
  const { isDarkMode, selectedProvider } = useTheme();
  const [selectedReportType, setSelectedReportType] = useState<string>('monthly');

  const reportTypes = [
    { id: 'monthly', name: 'Monthly Analysis Report', description: 'Comprehensive monthly SIM analysis with charts and trends' },
    { id: 'cancelled', name: 'Cancelled SIMs Report', description: 'SIMs marked as cancelled but still being billed' },
    { id: 'discrepancies', name: 'Billing Discrepancies', description: 'All billing discrepancies between provider and TechTool' },
    { id: 'active', name: 'Active Not Linked', description: 'Active SIMs without customer assignment' },
    { id: 'provider-only', name: 'Provider Only SIMs', description: 'SIMs in provider data but not in TechTool' },
    { id: 'techtool-only', name: 'TechTool Only SIMs', description: 'SIMs in TechTool but not in provider data' }
  ];

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'processing':
        return <Clock className="w-5 h-5 text-yellow-500" />;
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-500" />;
      default:
        return <AlertCircle className="w-5 h-5 text-gray-500" />;
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed':
        return 'Completed';
      case 'processing':
        return 'Processing';
      case 'failed':
        return 'Failed';
      default:
        return 'Unknown';
    }
  };

  const handleGenerateReport = () => {
    alert(`Generating ${reportTypes.find(t => t.id === selectedReportType)?.name}...`);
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
              <FileText className={`w-8 h-8 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
              <div>
                <h1 className={`text-2xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                  Reports
                </h1>
                <p className={`${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                  Generate and download SIM analysis reports
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Report Generation */}
          <div className="lg:col-span-1">
            <div className={`cryptix-card rounded-xl p-6 ${
              isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
            } backdrop-blur-sm border ${
              isDarkMode ? 'border-slate-700' : 'border-slate-200'
            }`}>
              <h2 className={`text-lg font-semibold mb-4 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Generate New Report
              </h2>
              
              <div className="space-y-4">
                <div>
                  <label className={`block text-sm font-medium mb-2 ${
                    isDarkMode ? 'text-slate-300' : 'text-slate-700'
                  }`}>
                    Report Type
                  </label>
                  <select
                    value={selectedReportType}
                    onChange={(e) => setSelectedReportType(e.target.value)}
                    className={`w-full px-3 py-2 border rounded-lg ${
                      isDarkMode 
                        ? 'bg-slate-700 border-slate-600 text-white' 
                        : 'bg-white border-slate-300 text-slate-900'
                    } focus:ring-2 focus:ring-teal-500 focus:border-teal-500`}
                  >
                    {reportTypes.map((type) => (
                      <option key={type.id} value={type.id}>
                        {type.name}
                      </option>
                    ))}
                  </select>
                  <p className={`text-sm mt-1 ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                    {reportTypes.find(t => t.id === selectedReportType)?.description}
                  </p>
                </div>

                <button
                  onClick={handleGenerateReport}
                  className={`w-full flex items-center justify-center space-x-2 px-4 py-2 rounded-lg font-medium transition-colors ${
                    isDarkMode
                      ? 'bg-teal-600 hover:bg-teal-700 text-white'
                      : 'bg-teal-600 hover:bg-teal-700 text-white'
                  }`}
                >
                  <BarChart3 className="w-4 h-4" />
                  <span>Generate Report</span>
                </button>
              </div>
            </div>
          </div>

          {/* Report History */}
          <div className="lg:col-span-2">
            <div className={`cryptix-card rounded-xl p-6 ${
              isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
            } backdrop-blur-sm border ${
              isDarkMode ? 'border-slate-700' : 'border-slate-200'
            }`}>
              <h2 className={`text-lg font-semibold mb-4 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Report History
              </h2>
              
              <div className="space-y-3">
                {mockReports.map((report) => (
                  <div
                    key={report.id}
                    className={`flex items-center justify-between p-4 rounded-lg border ${
                      isDarkMode 
                        ? 'bg-slate-700/50 border-slate-600' 
                        : 'bg-slate-50 border-slate-200'
                    }`}
                  >
                    <div className="flex items-center space-x-3">
                      {getStatusIcon(report.status)}
                      <div>
                        <p className={`font-medium ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                          {report.name}
                        </p>
                        <div className={`flex items-center space-x-4 text-sm ${
                          isDarkMode ? 'text-slate-400' : 'text-slate-600'
                        }`}>
                          <span className="flex items-center space-x-1">
                            <Calendar className="w-3 h-3" />
                            <span>{new Date(report.createdAt).toLocaleDateString()}</span>
                          </span>
                          {report.fileSize && (
                            <span>{report.fileSize}</span>
                          )}
                          <span className={`px-2 py-1 rounded-full text-xs ${
                            report.status === 'completed'
                              ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
                              : report.status === 'processing'
                              ? 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200'
                              : 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
                          }`}>
                            {getStatusText(report.status)}
                          </span>
                        </div>
                      </div>
                    </div>
                    
                    {report.status === 'completed' && report.downloadUrl && (
                      <button
                        className={`flex items-center space-x-1 px-3 py-1 rounded-lg text-sm font-medium transition-colors ${
                          isDarkMode
                            ? 'bg-teal-600 hover:bg-teal-700 text-white'
                            : 'bg-teal-600 hover:bg-teal-700 text-white'
                        }`}
                      >
                        <Download className="w-3 h-3" />
                        <span>Download</span>
                      </button>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ReportsPage;
