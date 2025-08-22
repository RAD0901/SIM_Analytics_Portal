import React from 'react';
import { BarChart3, RefreshCw } from 'lucide-react';
import { useDispatch } from 'react-redux';
import { AppDispatch } from '../../store';
import { fetchDashboardMetrics } from '../../store/slices/dashboardSlice';
import { Button } from '../ui/button';

const DashboardHeader: React.FC = () => {
  const dispatch = useDispatch<AppDispatch>();

  const handleRefresh = () => {
    dispatch(fetchDashboardMetrics());
  };

  return (
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-3">
        <BarChart3 className="h-8 w-8 text-blue-600" />
        <div>
          <h1 className="text-3xl font-bold text-gray-900">SIM Analytics Dashboard</h1>
          <p className="text-gray-600">Monitor SIM discrepancies and billing optimization</p>
        </div>
      </div>
      
      <Button
        onClick={handleRefresh}
        variant="outline"
        size="sm"
        className="flex items-center gap-2"
      >
        <RefreshCw className="h-4 w-4" />
        Refresh
      </Button>
    </div>
  );
};

export default DashboardHeader;
