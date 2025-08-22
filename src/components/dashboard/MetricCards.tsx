import React from 'react';
import { 
  AlertTriangle, 
  CheckCircle, 
  XCircle, 
  DollarSign,
  TrendingUp,
  TrendingDown,
  Calendar
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { DashboardMetrics } from '../../types';
import { formatNumber, formatCurrency, formatDate } from '../../lib/utils';

interface MetricCardsProps {
  metrics: DashboardMetrics | null;
}

const MetricCards: React.FC<MetricCardsProps> = ({ metrics }) => {
  if (!metrics) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {[...Array(4)].map((_, i) => (
          <Card key={i} className="animate-pulse">
            <CardHeader className="pb-2">
              <div className="h-4 bg-gray-200 rounded w-3/4"></div>
            </CardHeader>
            <CardContent>
              <div className="h-8 bg-gray-200 rounded w-1/2 mb-2"></div>
              <div className="h-3 bg-gray-200 rounded w-2/3"></div>
            </CardContent>
          </Card>
        ))}
      </div>
    );
  }

  const cards = [
    {
      title: 'Cancelled SIMs Still Billed',
      value: metrics.totalCancelledSims,
      icon: AlertTriangle,
      iconColor: 'text-red-600',
      bgColor: 'bg-red-50',
      trend: metrics.monthlyTrend?.[metrics.monthlyTrend.length - 1]?.cancelledSims,
      description: 'SIMs marked as cancelled but still in provider data'
    },
    {
      title: 'Active SIMs Not Linked',
      value: metrics.totalActiveNotLinked,
      icon: XCircle,
      iconColor: 'text-orange-600',
      bgColor: 'bg-orange-50',
      description: 'Active SIMs without customer assignment'
    },
    {
      title: 'Provider-Only SIMs',
      value: metrics.totalProviderOnly,
      icon: CheckCircle,
      iconColor: 'text-blue-600',
      bgColor: 'bg-blue-50',
      description: 'SIMs in provider data but not in TechTool'
    },
    {
      title: 'Potential Monthly Savings',
      value: formatCurrency(metrics.potentialMonthlySavings),
      icon: DollarSign,
      iconColor: 'text-green-600',
      bgColor: 'bg-green-50',
      trend: metrics.monthlyTrend?.[metrics.monthlyTrend.length - 1]?.savings,
      description: 'Est. savings from cancelled SIM optimization'
    }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {cards.map((card, index) => {
        const Icon = card.icon;
        const hasPositiveTrend = card.trend && card.trend > 0;
        const TrendIcon = hasPositiveTrend ? TrendingUp : TrendingDown;
        
        return (
          <Card key={index} className="relative overflow-hidden">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-gray-600">
                {card.title}
              </CardTitle>
              <div className={`p-2 rounded-full ${card.bgColor}`}>
                <Icon className={`h-4 w-4 ${card.iconColor}`} />
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-gray-900 mb-1">
                {typeof card.value === 'number' ? formatNumber(card.value) : card.value}
              </div>
              
              {card.trend && (
                <div className="flex items-center text-xs text-gray-600 mb-2">
                  <TrendIcon className={`h-3 w-3 mr-1 ${hasPositiveTrend ? 'text-red-500' : 'text-green-500'}`} />
                  <span>
                    {hasPositiveTrend ? '+' : ''}{formatNumber(card.trend)} from last month
                  </span>
                </div>
              )}
              
              <p className="text-xs text-gray-500">{card.description}</p>
            </CardContent>
          </Card>
        );
      })}
      
      {/* Last Import Date Card */}
      <Card className="md:col-span-2 lg:col-span-4">
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium text-gray-600">
            Last Data Import
          </CardTitle>
          <div className="p-2 rounded-full bg-gray-50">
            <Calendar className="h-4 w-4 text-gray-600" />
          </div>
        </CardHeader>
        <CardContent>
          <div className="text-lg font-semibold text-gray-900">
            {metrics.lastImportDate ? formatDate(metrics.lastImportDate) : 'No imports yet'}
          </div>
          <p className="text-xs text-gray-500 mt-1">
            Data freshness impacts analysis accuracy
          </p>
        </CardContent>
      </Card>
    </div>
  );
};

export default MetricCards;
