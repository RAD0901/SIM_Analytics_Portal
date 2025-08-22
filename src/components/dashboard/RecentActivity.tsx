import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { 
  FileText, 
  BarChart3, 
  AlertTriangle, 
  Clock,
  ExternalLink
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { RootState, AppDispatch } from '../../store';
import { fetchRecentActivity } from '../../store/slices/dashboardSlice';
import { formatDateTime } from '../../lib/utils';

const RecentActivity: React.FC = () => {
  const dispatch = useDispatch<AppDispatch>();
  const { recentActivity, isLoadingActivity } = useSelector((state: RootState) => state.dashboard);

  useEffect(() => {
    dispatch(fetchRecentActivity());
  }, [dispatch]);

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'import':
        return FileText;
      case 'analysis':
        return BarChart3;
      case 'error':
        return AlertTriangle;
      default:
        return Clock;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status?.toLowerCase()) {
      case 'completed':
      case 'success':
        return 'bg-green-100 text-green-800';
      case 'failed':
      case 'error':
        return 'bg-red-100 text-red-800';
      case 'processing':
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  if (isLoadingActivity) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Recent Activity</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="flex items-center space-x-4 animate-pulse">
                <div className="h-10 w-10 bg-gray-200 rounded-full"></div>
                <div className="flex-1 space-y-2">
                  <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                  <div className="h-3 bg-gray-200 rounded w-1/2"></div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          Recent Activity
          <Badge variant="outline" className="ml-2">
            {recentActivity.length} items
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        {recentActivity.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <Clock className="h-8 w-8 mx-auto mb-2" />
            <p>No recent activity</p>
          </div>
        ) : (
          <div className="space-y-4">
            {recentActivity.map((activity, index) => {
              const Icon = getActivityIcon(activity.type);
              
              return (
                <div key={index} className="flex items-start space-x-4 p-3 rounded-lg hover:bg-gray-50 transition-colors">
                  <div className="flex-shrink-0">
                    <div className="p-2 bg-blue-100 rounded-full">
                      <Icon className="h-4 w-4 text-blue-600" />
                    </div>
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium text-gray-900 truncate">
                        {activity.message}
                      </p>
                      {activity.status && (
                        <Badge className={getStatusColor(activity.status)} variant="outline">
                          {activity.status}
                        </Badge>
                      )}
                    </div>
                    
                    <div className="mt-1 flex items-center text-xs text-gray-500">
                      <Clock className="h-3 w-3 mr-1" />
                      {formatDateTime(activity.timestamp)}
                    </div>
                    
                    {activity.details && (
                      <div className="mt-2 text-xs text-gray-600">
                        {activity.type === 'import' && activity.details.provider && (
                          <span className="inline-flex items-center px-2 py-1 rounded-full bg-blue-100 text-blue-800 mr-2">
                            {activity.details.provider}
                          </span>
                        )}
                        {activity.details.records && (
                          <span>Records: {activity.details.records.toLocaleString()}</span>
                        )}
                        {activity.details.discrepancies && (
                          <span>Discrepancies: {activity.details.discrepancies.toLocaleString()}</span>
                        )}
                        {activity.details.matched && (
                          <span>Matched: {activity.details.matched.toLocaleString()}</span>
                        )}
                      </div>
                    )}
                  </div>
                  
                  {activity.link && (
                    <div className="flex-shrink-0">
                      <button className="text-blue-600 hover:text-blue-800 transition-colors">
                        <ExternalLink className="h-4 w-4" />
                      </button>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default RecentActivity;
