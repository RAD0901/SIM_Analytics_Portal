import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { 
  AlertTriangle, 
  CheckCircle, 
  XCircle, 
  Database,
  TrendingUp,
  TrendingDown
} from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';
import { PROVIDER_THEMES } from '../../config/environment';

// Provider-specific mock data for analysis
const mockAnalysisData = {
  cancelledSims: [
    // MTN
    { simNumber: '89270123456789012345', cellNumber: '27123456789', provider: 'mtn', customer: 'Acme Corp', dateRemoved: '2024-11-15', monthlyCost: 60 },
    { simNumber: '89270123456789012347', cellNumber: '27123456791', provider: 'mtn', customer: 'Digital Inc', dateRemoved: '2024-12-01', monthlyCost: 60 },
    { simNumber: '89270123456789012355', cellNumber: '27123456801', provider: 'mtn', customer: 'MTN Business', dateRemoved: '2024-11-28', monthlyCost: 85 },
    
    // Vodacom
    { simNumber: '89270123456789012346', cellNumber: '27123456790', provider: 'vodacom', customer: 'Tech Solutions', dateRemoved: '2024-11-20', monthlyCost: 60 },
    { simNumber: '89270123456789012356', cellNumber: '27123456802', provider: 'vodacom', customer: 'Vodacom Enterprise', dateRemoved: '2024-12-05', monthlyCost: 75 },
    
    // Airtel
    { simNumber: '89270123456789012357', cellNumber: '27123456803', provider: 'airtel', customer: 'Airtel Business', dateRemoved: '2024-11-25', monthlyCost: 55 },
    { simNumber: '89270123456789012358', cellNumber: '27123456804', provider: 'airtel', customer: 'Network Solutions', dateRemoved: '2024-12-02', monthlyCost: 65 },
    
    // Telkom
    { simNumber: '89270123456789012359', cellNumber: '27123456805', provider: 'telkom', customer: 'Telkom Mobile', dateRemoved: '2024-11-18', monthlyCost: 70 },
    { simNumber: '89270123456789012360', cellNumber: '27123456806', provider: 'telkom', customer: 'Corporate Tel', dateRemoved: '2024-12-03', monthlyCost: 80 },
    
    // Vodafone
    { simNumber: '89270123456789012361', cellNumber: '27123456807', provider: 'vodafone', customer: 'Vodafone Business', dateRemoved: '2024-11-22', monthlyCost: 68 },
    { simNumber: '89270123456789012362', cellNumber: '27123456808', provider: 'vodafone', customer: 'Global Connect', dateRemoved: '2024-12-04', monthlyCost: 72 },
    
    // Linksfield
    { simNumber: '89270123456789012363', cellNumber: '27123456809', provider: 'linksfield', customer: 'Linksfield Networks', dateRemoved: '2024-11-26', monthlyCost: 58 },
    
    // Cell C
    { simNumber: '89270123456789012364', cellNumber: '27123456810', provider: 'cellc', customer: 'Cell C Business', dateRemoved: '2024-11-30', monthlyCost: 62 },
    { simNumber: '89270123456789012365', cellNumber: '27123456811', provider: 'cellc', customer: 'Purple Networks', dateRemoved: '2024-12-06', monthlyCost: 67 },
  ],
  activeNotLinked: [
    // MTN
    { simNumber: '89270123456789012348', cellNumber: '27123456792', provider: 'mtn', status: 'Active', dateAdded: '2024-10-15' },
    { simNumber: '89270123456789012366', cellNumber: '27123456812', provider: 'mtn', status: 'Provisioned', dateAdded: '2024-11-10' },
    
    // Vodacom
    { simNumber: '89270123456789012349', cellNumber: '27123456793', provider: 'vodacom', status: 'Provisioned', dateAdded: '2024-11-01' },
    { simNumber: '89270123456789012367', cellNumber: '27123456813', provider: 'vodacom', status: 'Active', dateAdded: '2024-11-12' },
    
    // Airtel
    { simNumber: '89270123456789012368', cellNumber: '27123456814', provider: 'airtel', status: 'Active', dateAdded: '2024-10-28' },
    
    // Telkom
    { simNumber: '89270123456789012369', cellNumber: '27123456815', provider: 'telkom', status: 'Provisioned', dateAdded: '2024-11-05' },
    { simNumber: '89270123456789012370', cellNumber: '27123456816', provider: 'telkom', status: 'Active', dateAdded: '2024-11-08' },
    
    // Vodafone
    { simNumber: '89270123456789012371', cellNumber: '27123456817', provider: 'vodafone', status: 'Active', dateAdded: '2024-10-20' },
    
    // Linksfield
    { simNumber: '89270123456789012372', cellNumber: '27123456818', provider: 'linksfield', status: 'Provisioned', dateAdded: '2024-11-15' },
    
    // Cell C
    { simNumber: '89270123456789012373', cellNumber: '27123456819', provider: 'cellc', status: 'Active', dateAdded: '2024-11-02' },
  ],
  providerOnly: [
    // MTN
    { simNumber: '89270123456789012350', cellNumber: '27123456794', provider: 'mtn' },
    { simNumber: '89270123456789012352', cellNumber: '27123456796', provider: 'mtn' },
    { simNumber: '89270123456789012374', cellNumber: '27123456820', provider: 'mtn' },
    
    // Vodacom
    { simNumber: '89270123456789012351', cellNumber: '27123456795', provider: 'vodacom' },
    { simNumber: '89270123456789012375', cellNumber: '27123456821', provider: 'vodacom' },
    
    // Airtel
    { simNumber: '89270123456789012376', cellNumber: '27123456822', provider: 'airtel' },
    
    // Telkom
    { simNumber: '89270123456789012377', cellNumber: '27123456823', provider: 'telkom' },
    { simNumber: '89270123456789012378', cellNumber: '27123456824', provider: 'telkom' },
    
    // Vodafone
    { simNumber: '89270123456789012379', cellNumber: '27123456825', provider: 'vodafone' },
    
    // Linksfield
    { simNumber: '89270123456789012380', cellNumber: '27123456826', provider: 'linksfield' },
    
    // Cell C
    { simNumber: '89270123456789012381', cellNumber: '27123456827', provider: 'cellc' },
    { simNumber: '89270123456789012382', cellNumber: '27123456828', provider: 'cellc' },
  ],
  techToolOnly: [
    // These don't have providers, but we'll assign them based on patterns for demo
    { simNumber: '89270123456789012353', cellNumber: '27123456797', status: 'Active', customer: 'Global Systems', assignedProvider: 'mtn' },
    { simNumber: '89270123456789012354', cellNumber: '27123456798', status: 'Provisioned', customer: 'Network Pro', assignedProvider: 'vodacom' },
    { simNumber: '89270123456789012383', cellNumber: '27123456829', status: 'Active', customer: 'Tech Corp', assignedProvider: 'airtel' },
    { simNumber: '89270123456789012384', cellNumber: '27123456830', status: 'Provisioned', customer: 'Data Systems', assignedProvider: 'telkom' },
    { simNumber: '89270123456789012385', cellNumber: '27123456831', status: 'Active', customer: 'Mobile Solutions', assignedProvider: 'vodafone' },
    { simNumber: '89270123456789012386', cellNumber: '27123456832', status: 'Provisioned', customer: 'Connect Plus', assignedProvider: 'linksfield' },
    { simNumber: '89270123456789012387', cellNumber: '27123456833', status: 'Active', customer: 'Purple Tech', assignedProvider: 'cellc' },
  ]
};

const AnalysisPage: React.FC = () => {
  const { isDarkMode, selectedProvider } = useTheme();
  const location = useLocation();
  const navigate = useNavigate();
  
  // Get initial tab from URL query parameter
  const getInitialTab = (): 'cancelled' | 'active' | 'provider' | 'techtool' => {
    const params = new URLSearchParams(location.search);
    const tab = params.get('tab');
    
    switch (tab) {
      case 'cancelledSims':
        return 'cancelled';
      case 'activeNotLinked':
        return 'active';
      case 'providerOnly':
        return 'provider';
      case 'techToolOnly':
        return 'techtool';
      case 'savings':
        return 'cancelled'; // Default to cancelled SIMs for savings
      default:
        return 'cancelled';
    }
  };

  const [activeTab, setActiveTab] = useState<'cancelled' | 'active' | 'provider' | 'techtool'>(getInitialTab());

  // Update tab when URL changes
  useEffect(() => {
    setActiveTab(getInitialTab());
  }, [location.search]);

  // Update URL when tab changes internally
  const handleTabChange = (newTab: 'cancelled' | 'active' | 'provider' | 'techtool') => {
    setActiveTab(newTab);
    // Update URL without triggering navigation
    const params = new URLSearchParams(location.search);
    const tabParam = newTab === 'cancelled' ? 'cancelledSims' : 
                    newTab === 'active' ? 'activeNotLinked' :
                    newTab === 'provider' ? 'providerOnly' : 'techToolOnly';
    params.set('tab', tabParam);
    navigate(`${location.pathname}?${params.toString()}`, { replace: true });
  };

  // Filter data based on selected provider
  const getProviderFilteredData = () => {
    return {
      cancelledSims: mockAnalysisData.cancelledSims.filter(item => item.provider === selectedProvider),
      activeNotLinked: mockAnalysisData.activeNotLinked.filter(item => item.provider === selectedProvider),
      providerOnly: mockAnalysisData.providerOnly.filter(item => item.provider === selectedProvider),
      techToolOnly: mockAnalysisData.techToolOnly.filter(item => item.assignedProvider === selectedProvider),
    };
  };

  const filteredData = getProviderFilteredData();

  const tabs = [
    { id: 'cancelled', label: 'Cancelled SIMs Still Billed', count: filteredData.cancelledSims.length, icon: <AlertTriangle className="w-4 h-4" /> },
    { id: 'active', label: 'Active Not Linked', count: filteredData.activeNotLinked.length, icon: <CheckCircle className="w-4 h-4" /> },
    { id: 'provider', label: 'Provider Only', count: filteredData.providerOnly.length, icon: <TrendingUp className="w-4 h-4" /> },
    { id: 'techtool', label: 'TechTool Only', count: filteredData.techToolOnly.length, icon: <TrendingDown className="w-4 h-4" /> },
  ];

  const getTableData = () => {
    switch (activeTab) {
      case 'cancelled':
        return filteredData.cancelledSims;
      case 'active':
        return filteredData.activeNotLinked;
      case 'provider':
        return filteredData.providerOnly;
      case 'techtool':
        return filteredData.techToolOnly;
      default:
        return [];
    }
  };

  const getTableColumns = () => {
    const baseColumns = ['SIM Number', 'Cell Number'];
    
    switch (activeTab) {
      case 'cancelled':
        return [...baseColumns, 'Provider', 'Customer', 'Date Removed', 'Monthly Cost'];
      case 'active':
        return [...baseColumns, 'Provider', 'Status', 'Date Added'];
      case 'provider':
        return [...baseColumns, 'Provider'];
      case 'techtool':
        return [...baseColumns, 'Status', 'Customer'];
      default:
        return baseColumns;
    }
  };

  const renderTableCell = (item: any, column: string) => {
    switch (column) {
      case 'SIM Number':
        return <span className="font-mono text-sm">{item.simNumber}</span>;
      case 'Cell Number':
        return <span className="font-mono text-sm">{item.cellNumber}</span>;
      case 'Provider':
        const providerKey = item.provider || item.assignedProvider;
        const providerName = PROVIDER_THEMES[providerKey]?.name || providerKey;
        const getProviderColor = (provider: string) => {
          switch (provider) {
            case 'mtn':
              return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200';
            case 'vodacom':
              return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200';
            case 'airtel':
              return 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200';
            case 'telkom':
              return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200';
            case 'vodafone':
              return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200';
            case 'linksfield':
              return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200';
            case 'cellc':
              return 'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200';
            default:
              return 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200';
          }
        };
        return (
          <span className={`px-2 py-1 rounded-full text-xs font-medium ${getProviderColor(providerKey)}`}>
            {providerName}
          </span>
        );
      case 'Status':
        return (
          <span className={`px-2 py-1 rounded-full text-xs font-medium ${
            item.status === 'Active' 
              ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
              : 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200'
          }`}>
            {item.status}
          </span>
        );
      case 'Monthly Cost':
        return <span className="font-medium">R{item.monthlyCost}</span>;
      case 'Customer':
        return <span>{item.customer}</span>;
      case 'Date Removed':
      case 'Date Added':
        return <span className="text-sm">{item.dateRemoved || item.dateAdded}</span>;
      default:
        return <span>{item[column.toLowerCase().replace(' ', '')]}</span>;
    }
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
              <Database className={`w-8 h-8 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
              <div>
                <h1 className={`text-2xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                  SIM Data Analysis
                </h1>
                <p className={`${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                  Analyze SIM discrepancies and billing issues
                </p>
              </div>
            </div>
            
            {/* Provider Context Indicator */}
            <div className={`flex items-center gap-3 px-4 py-2 rounded-lg ${
              isDarkMode ? 'bg-slate-700/50' : 'bg-slate-100/50'
            }`}>
              <div className={`w-3 h-3 rounded-full ${
                selectedProvider === 'mtn' ? 'bg-yellow-400' :
                selectedProvider === 'vodacom' ? 'bg-red-400' :
                selectedProvider === 'airtel' ? 'bg-orange-400' :
                selectedProvider === 'telkom' ? 'bg-blue-400' :
                selectedProvider === 'vodafone' ? 'bg-red-500' :
                selectedProvider === 'linksfield' ? 'bg-green-500' :
                selectedProvider === 'cellc' ? 'bg-purple-500' : 'bg-blue-400'
              }`} />
              <span className={`text-sm font-medium ${
                isDarkMode ? 'text-slate-300' : 'text-slate-700'
              }`}>
                Analyzing: {PROVIDER_THEMES[selectedProvider]?.name || selectedProvider}
              </span>
            </div>
          </div>
        </div>

        {/* Analysis Tabs */}
        <div className={`cryptix-card rounded-xl ${
          isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
        } backdrop-blur-sm border ${
          isDarkMode ? 'border-slate-700' : 'border-slate-200'
        }`}>
          {/* Tab Navigation */}
          <div className="border-b border-slate-200 dark:border-slate-700">
            <nav className="flex space-x-8 px-6 py-4">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => handleTabChange(tab.id as any)}
                  className={`flex items-center space-x-2 py-2 px-3 border-b-2 font-medium text-sm transition-colors ${
                    activeTab === tab.id
                      ? isDarkMode
                        ? 'border-teal-400 text-teal-400'
                        : 'border-teal-500 text-teal-600'
                      : 'border-transparent text-slate-500 hover:text-slate-700 dark:hover:text-slate-300'
                  }`}
                >
                  {tab.icon}
                  <span>{tab.label}</span>
                  <span className={`ml-2 px-2 py-1 rounded-full text-xs ${
                    isDarkMode ? 'bg-slate-700 text-slate-300' : 'bg-slate-100 text-slate-600'
                  }`}>
                    {tab.count}
                  </span>
                </button>
              ))}
            </nav>
          </div>

          {/* Table Content */}
          <div className="p-6">
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-slate-200 dark:divide-slate-700">
                <thead className={`${isDarkMode ? 'bg-slate-700' : 'bg-slate-50'}`}>
                  <tr>
                    {getTableColumns().map((column) => (
                      <th
                        key={column}
                        className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                          isDarkMode ? 'text-slate-300' : 'text-slate-500'
                        }`}
                      >
                        {column}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className={`divide-y ${isDarkMode ? 'divide-slate-700' : 'divide-slate-200'}`}>
                  {getTableData().map((item, index) => (
                    <tr key={index} className={`${
                      isDarkMode ? 'hover:bg-slate-700' : 'hover:bg-slate-50'
                    } transition-colors`}>
                      {getTableColumns().map((column) => (
                        <td key={column} className={`px-6 py-4 whitespace-nowrap text-sm ${
                          isDarkMode ? 'text-slate-300' : 'text-slate-900'
                        }`}>
                          {renderTableCell(item, column)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {getTableData().length === 0 && (
              <div className={`text-center py-12 ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
                <XCircle className="w-12 h-12 mx-auto mb-4 opacity-50" />
                <p className="font-medium">No {tabs.find(tab => tab.id === activeTab)?.label.toLowerCase()} data for {PROVIDER_THEMES[selectedProvider]?.name || selectedProvider}</p>
                <p className="text-sm mt-1">Switch to a different provider or analysis type to view available data</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalysisPage;
