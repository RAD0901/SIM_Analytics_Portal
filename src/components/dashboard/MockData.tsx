import React from 'react';
import { useDispatch } from 'react-redux';
import { AppDispatch } from '../../store';
import { fetchDashboardMetrics } from '../../store/slices/dashboardSlice';

// Mock data for testing when backend is not available
const mockDashboardData = {
  totalCancelledSims: 247,
  totalActiveNotLinked: 138,
  totalProviderOnly: 89,
  totalTechToolOnly: 42,
  potentialMonthlySavings: 1235.0,
  lastImportDate: new Date().toISOString(),
  monthlyTrend: [
    { month: "2025-01", cancelledSims: 180, savings: 900 },
    { month: "2025-02", cancelledSims: 195, savings: 975 },
    { month: "2025-03", cancelledSims: 210, savings: 1050 },
    { month: "2025-04", cancelledSims: 225, savings: 1125 },
    { month: "2025-05", cancelledSims: 235, savings: 1175 },
    { month: "2025-06", cancelledSims: 247, savings: 1235 }
  ]
};

// Mock recent activity data
const mockRecentActivity = [
  {
    type: "import",
    message: "Data imported from MTN TNET: mtn_june_2025.xlsx",
    timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(), // 2 hours ago
    status: "completed",
    details: {
      provider: "MTN",
      records: 1247
    }
  },
  {
    type: "analysis",
    message: "Analysis completed: Cancelled SIMs Detection",
    timestamp: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(), // 4 hours ago
    status: "completed",
    details: {
      discrepancies: 247,
      matched: 1053
    }
  },
  {
    type: "import",
    message: "Data imported from Vodacom SDR: vodacom_june_2025.xlsx",
    timestamp: new Date(Date.now() - 6 * 60 * 60 * 1000).toISOString(), // 6 hours ago
    status: "completed",
    details: {
      provider: "Vodacom",
      records: 892
    }
  },
  {
    type: "import",
    message: "Data imported from TechTool: techtool_export_june.csv",
    timestamp: new Date(Date.now() - 8 * 60 * 60 * 1000).toISOString(), // 8 hours ago
    status: "completed",
    details: {
      provider: "TechTool",
      records: 1501
    }
  },
  {
    type: "analysis",
    message: "Analysis completed: Active SIMs Not Linked",
    timestamp: new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString(), // 1 day ago
    status: "completed",
    details: {
      discrepancies: 138,
      matched: 1362
    }
  }
];

interface MockDataControlsProps {
  onUseMockData: () => void;
}

const MockDataControls: React.FC<MockDataControlsProps> = ({ onUseMockData }) => {
  const dispatch = useDispatch<AppDispatch>();

  const handleRefreshReal = () => {
    dispatch(fetchDashboardMetrics());
  };

  return (
    <div className="flex gap-2 mb-4 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
      <div className="flex-1">
        <p className="text-sm text-yellow-800">
          <strong>Development Mode:</strong> Choose data source for testing
        </p>
      </div>
      <button
        onClick={onUseMockData}
        className="px-3 py-1 bg-yellow-600 text-white rounded text-sm hover:bg-yellow-700 transition-colors"
      >
        Use Mock Data
      </button>
      <button
        onClick={handleRefreshReal}
        className="px-3 py-1 bg-blue-600 text-white rounded text-sm hover:bg-blue-700 transition-colors"
      >
        Fetch Real Data
      </button>
    </div>
  );
};

export { mockDashboardData, mockRecentActivity, MockDataControls };
