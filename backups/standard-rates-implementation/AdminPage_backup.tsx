import React, { useState } from 'react';
import { 
  Users, 
  UserPlus, 
  Shield, 
  Database,
  Activity,
  Settings,
  Trash2,
  Edit,
  Eye,
  DollarSign,
  Plus
} from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';
import { useStandardRates } from '../../hooks/useStandardRates';

// Mock data for users
const mockUsers = [
  {
    id: '1',
    name: 'John Smith',
    email: 'john.smith@sabreradio.com',
    role: 'Admin',
    status: 'Active',
    lastLogin: '2024-12-20T10:30:00Z',
    createdAt: '2024-01-15T09:00:00Z'
  },
  {
    id: '2',
    name: 'Sarah Johnson',
    email: 'sarah.johnson@sabreradio.com',
    role: 'Analyst',
    status: 'Active',
    lastLogin: '2024-12-19T16:45:00Z',
    createdAt: '2024-02-10T11:30:00Z'
  },
  {
    id: '3',
    name: 'Mike Wilson',
    email: 'mike.wilson@sabreradio.com',
    role: 'Viewer',
    status: 'Inactive',
    lastLogin: '2024-12-10T14:20:00Z',
    createdAt: '2024-03-05T08:15:00Z'
  }
];

const AdminPage: React.FC = () => {
  const { isDarkMode, selectedProvider } = useTheme();
  const [activeTab, setActiveTab] = useState<'users' | 'system' | 'audit' | 'rates'>('users');
  const [showAddUser, setShowAddUser] = useState(false);
  const [editingRate, setEditingRate] = useState<string | null>(null);
  const [editRate, setEditRate] = useState<{ rate: number; notes: string }>({ rate: 0, notes: '' });
  
  const { rates, loading: ratesLoading, error: ratesError, updateRate } = useStandardRates();

  const tabs = [
    { id: 'users', label: 'User Management', icon: <Users className="w-4 h-4" /> },
    { id: 'rates', label: 'Standard Rates', icon: <DollarSign className="w-4 h-4" /> },
    { id: 'system', label: 'System Settings', icon: <Settings className="w-4 h-4" /> },
    { id: 'audit', label: 'Audit Log', icon: <Activity className="w-4 h-4" /> }
  ];

  const getRoleColor = (role: string) => {
    switch (role) {
      case 'Admin':
        return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200';
      case 'Analyst':
        return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200';
      case 'Viewer':
        return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200';
      default:
        return 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200';
    }
  };

  const getStatusColor = (status: string) => {
    return status === 'Active'
      ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
      : 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200';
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
              <Shield className={`w-8 h-8 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
              <div>
                <h1 className={`text-2xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                  Administration
                </h1>
                <p className={`${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                  Manage users, system settings, and audit logs
                </p>
              </div>
            </div>
            {activeTab === 'users' && (
              <button
                onClick={() => setShowAddUser(true)}
                className={`flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-colors ${
                  isDarkMode
                    ? 'bg-teal-600 hover:bg-teal-700 text-white'
                    : 'bg-teal-600 hover:bg-teal-700 text-white'
                }`}
              >
                <UserPlus className="w-4 h-4" />
                <span>Add User</span>
              </button>
            )}
          </div>
        </div>

        {/* Admin Tabs */}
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
                  onClick={() => setActiveTab(tab.id as any)}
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
                </button>
              ))}
            </nav>
          </div>

          {/* Tab Content */}
          <div className="p-6">
            {activeTab === 'users' && (
              <div>
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-slate-200 dark:divide-slate-700">
                    <thead className={`${isDarkMode ? 'bg-slate-700' : 'bg-slate-50'}`}>
                      <tr>
                        <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                          isDarkMode ? 'text-slate-300' : 'text-slate-500'
                        }`}>
                          User
                        </th>
                        <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                          isDarkMode ? 'text-slate-300' : 'text-slate-500'
                        }`}>
                          Role
                        </th>
                        <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                          isDarkMode ? 'text-slate-300' : 'text-slate-500'
                        }`}>
                          Status
                        </th>
                        <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                          isDarkMode ? 'text-slate-300' : 'text-slate-500'
                        }`}>
                          Last Login
                        </th>
                        <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                          isDarkMode ? 'text-slate-300' : 'text-slate-500'
                        }`}>
                          Actions
                        </th>
                      </tr>
                    </thead>
                    <tbody className={`divide-y ${isDarkMode ? 'divide-slate-700' : 'divide-slate-200'}`}>
                      {mockUsers.map((user) => (
                        <tr key={user.id} className={`${
                          isDarkMode ? 'hover:bg-slate-700' : 'hover:bg-slate-50'
                        } transition-colors`}>
                          <td className={`px-6 py-4 whitespace-nowrap ${
                            isDarkMode ? 'text-slate-300' : 'text-slate-900'
                          }`}>
                            <div>
                              <div className="text-sm font-medium">{user.name}</div>
                              <div className={`text-sm ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
                                {user.email}
                              </div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <span className={`px-2 py-1 rounded-full text-xs font-medium ${getRoleColor(user.role)}`}>
                              {user.role}
                            </span>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(user.status)}`}>
                              {user.status}
                            </span>
                          </td>
                          <td className={`px-6 py-4 whitespace-nowrap text-sm ${
                            isDarkMode ? 'text-slate-300' : 'text-slate-900'
                          }`}>
                            {new Date(user.lastLogin).toLocaleDateString()}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm">
                            <div className="flex space-x-2">
                              <button className={`p-1 rounded ${
                                isDarkMode ? 'hover:bg-slate-600' : 'hover:bg-slate-100'
                              }`}>
                                <Eye className="w-4 h-4" />
                              </button>
                              <button className={`p-1 rounded ${
                                isDarkMode ? 'hover:bg-slate-600' : 'hover:bg-slate-100'
                              }`}>
                                <Edit className="w-4 h-4" />
                              </button>
                              <button className={`p-1 rounded ${
                                isDarkMode ? 'hover:bg-slate-600' : 'hover:bg-slate-100'
                              }`}>
                                <Trash2 className="w-4 h-4 text-red-500" />
                              </button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {activeTab === 'system' && (
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className={`p-4 rounded-lg ${
                    isDarkMode ? 'bg-slate-700/50' : 'bg-slate-50'
                  }`}>
                    <div className="flex items-center space-x-3 mb-3">
                      <Database className={`w-5 h-5 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
                      <h3 className={`font-medium ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                        Database Settings
                      </h3>
                    </div>
                    <p className={`text-sm mb-3 ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                      Configure database connection and backup settings
                    </p>
                    <button className={`text-sm px-3 py-1 rounded ${
                      isDarkMode
                        ? 'bg-teal-600 hover:bg-teal-700 text-white'
                        : 'bg-teal-600 hover:bg-teal-700 text-white'
                    }`}>
                      Configure
                    </button>
                  </div>

                  <div className={`p-4 rounded-lg ${
                    isDarkMode ? 'bg-slate-700/50' : 'bg-slate-50'
                  }`}>
                    <div className="flex items-center space-x-3 mb-3">
                      <Shield className={`w-5 h-5 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
                      <h3 className={`font-medium ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                        Security Settings
                      </h3>
                    </div>
                    <p className={`text-sm mb-3 ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                      Manage authentication and security policies
                    </p>
                    <button className={`text-sm px-3 py-1 rounded ${
                      isDarkMode
                        ? 'bg-teal-600 hover:bg-teal-700 text-white'
                        : 'bg-teal-600 hover:bg-teal-700 text-white'
                    }`}>
                      Configure
                    </button>
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'rates' && (
              <div className="space-y-6">
                <div className="flex justify-between items-center">
                  <h3 className={`text-lg font-medium ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                    Standard Rates Management
                  </h3>
                </div>

                {ratesError && (
                  <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
                    Error: {ratesError}
                  </div>
                )}

                <div className={`rounded-lg border ${
                  isDarkMode ? 'border-slate-600 bg-slate-800' : 'border-slate-200 bg-white'
                }`}>
                  {ratesLoading ? (
                    <div className="p-8 text-center">
                      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-teal-600 mx-auto"></div>
                      <p className={`mt-2 ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                        Loading standard rates...
                      </p>
                    </div>
                  ) : (
                    <div className="overflow-x-auto">
                      <table className="min-w-full divide-y divide-slate-200 dark:divide-slate-600">
                        <thead className={isDarkMode ? 'bg-slate-700' : 'bg-slate-50'}>
                          <tr>
                            <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                              isDarkMode ? 'text-slate-300' : 'text-slate-500'
                            }`}>
                              Provider
                            </th>
                            <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                              isDarkMode ? 'text-slate-300' : 'text-slate-500'
                            }`}>
                              Monthly Rate
                            </th>
                            <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                              isDarkMode ? 'text-slate-300' : 'text-slate-500'
                            }`}>
                              Effective Date
                            </th>
                            <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                              isDarkMode ? 'text-slate-300' : 'text-slate-500'
                            }`}>
                              Last Updated By
                            </th>
                            <th className={`px-6 py-3 text-left text-xs font-medium uppercase tracking-wider ${
                              isDarkMode ? 'text-slate-300' : 'text-slate-500'
                            }`}>
                              Actions
                            </th>
                          </tr>
                        </thead>
                        <tbody className={`divide-y ${isDarkMode ? 'divide-slate-600' : 'divide-slate-200'}`}>
                          {rates.length === 0 ? (
                            <tr>
                              <td colSpan={5} className="px-6 py-8 text-center">
                                <p className={isDarkMode ? 'text-slate-400' : 'text-slate-500'}>
                                  No standard rates configured. Default rates will be used.
                                </p>
                              </td>
                            </tr>
                          ) : (
                            rates.map((rate) => (
                              <tr key={rate.id} className={isDarkMode ? 'bg-slate-800' : 'bg-white'}>
                                <td className={`px-6 py-4 whitespace-nowrap ${
                                  isDarkMode ? 'text-white' : 'text-slate-900'
                                }`}>
                                  <div className="flex items-center">
                                    <div className={`w-3 h-3 rounded-full mr-3 ${
                                      rate.provider === 'MTN' ? 'bg-yellow-500' : 'bg-red-500'
                                    }`}></div>
                                    <span className="font-medium">{rate.provider}</span>
                                  </div>
                                </td>
                                <td className={`px-6 py-4 whitespace-nowrap ${
                                  isDarkMode ? 'text-slate-300' : 'text-slate-900'
                                }`}>
                                  {editingRate === rate.id ? (
                                    <input
                                      type="number"
                                      step="0.01"
                                      value={editRate.rate}
                                      onChange={(e) => setEditRate(prev => ({ ...prev, rate: parseFloat(e.target.value) || 0 }))}
                                      className={`w-24 px-2 py-1 border rounded font-mono ${
                                        isDarkMode 
                                          ? 'bg-slate-700 border-slate-600 text-white' 
                                          : 'bg-white border-slate-300 text-slate-900'
                                      }`}
                                    />
                                  ) : (
                                    <span className="font-mono">R{rate.monthly_rate.toFixed(2)}</span>
                                  )}
                                </td>
                                <td className={`px-6 py-4 whitespace-nowrap text-sm ${
                                  isDarkMode ? 'text-slate-300' : 'text-slate-900'
                                }`}>
                                  {new Date(rate.effective_date).toLocaleDateString()}
                                </td>
                                <td className={`px-6 py-4 whitespace-nowrap text-sm ${
                                  isDarkMode ? 'text-slate-300' : 'text-slate-900'
                                }`}>
                                  {rate.updated_by}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm">
                                  <div className="flex space-x-2">
                                    {editingRate === rate.id ? (
                                      <>
                                        <button
                                          onClick={async () => {
                                            try {
                                              await updateRate(rate.id, { monthly_rate: editRate.rate, notes: editRate.notes });
                                              setEditingRate(null);
                                            } catch (err) {
                                              // Error is handled by the hook
                                            }
                                          }}
                                          className="px-2 py-1 bg-green-600 hover:bg-green-700 text-white text-xs rounded"
                                        >
                                          Save
                                        </button>
                                        <button
                                          onClick={() => setEditingRate(null)}
                                          className="px-2 py-1 bg-gray-600 hover:bg-gray-700 text-white text-xs rounded"
                                        >
                                          Cancel
                                        </button>
                                      </>
                                    ) : (
                                      <button
                                        onClick={() => {
                                          setEditingRate(rate.id);
                                          setEditRate({ rate: rate.monthly_rate, notes: rate.notes || '' });
                                        }}
                                        className={`p-1 rounded ${
                                          isDarkMode ? 'hover:bg-slate-600' : 'hover:bg-slate-100'
                                        }`}
                                      >
                                        <Edit className="w-4 h-4" />
                                      </button>
                                    )}
                                  </div>
                                </td>
                              </tr>
                            ))
                          )}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>

                <div className={`p-4 rounded-lg ${isDarkMode ? 'bg-slate-700/50' : 'bg-slate-50'}`}>
                  <h4 className={`font-medium mb-2 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                    Rate Management Information
                  </h4>
                  <ul className={`text-sm space-y-1 ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                    <li>• Standard rates are used for calculating potential monthly savings</li>
                    <li>• Rates can be updated to reflect current provider pricing</li>
                    <li>• All rate changes are logged for audit purposes</li>
                    <li>• Rate updates take effect immediately for new calculations</li>
                    <li>• Current rates: MTN (R3.80), VODACOM (R4.26) from provider agreements</li>
                  </ul>
                </div>
              </div>
            )}

            {activeTab === 'audit' && (
              <div>
                <p className={`text-center py-12 ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
                  Audit log functionality coming soon...
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminPage;
