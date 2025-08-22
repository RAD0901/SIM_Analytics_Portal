import { useEffect, useCallback, useRef } from 'react';
import { useDispatch } from 'react-redux';
import type { AppDispatch } from '../store';
import { getReportById, updateReportStatus } from '../store/slices/reportsSlice';
import { ReportHistory } from '../types';

// Typed hook
const useAppDispatch = () => useDispatch<AppDispatch>();

interface UseReportPollingProps {
  reportId: string;
  enabled?: boolean;
  interval?: number;
  onStatusChange?: (report: ReportHistory) => void;
  onCompleted?: (report: ReportHistory) => void;
  onFailed?: (report: ReportHistory) => void;
}

interface UseReportPollingReturn {
  startPolling: () => void;
  stopPolling: () => void;
  isPolling: boolean;
}

export const useReportPolling = ({
  reportId,
  enabled = true,
  interval = 3000, // Poll every 3 seconds
  onStatusChange,
  onCompleted,
  onFailed,
}: UseReportPollingProps): UseReportPollingReturn => {
  const dispatch = useAppDispatch();
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const isPollingRef = useRef(false);
  const lastStatusRef = useRef<string | null>(null);

  const pollReportStatus = useCallback(async () => {
    try {
      const result = await dispatch(getReportById(reportId)).unwrap();
      
      // Check if status has changed
      if (lastStatusRef.current !== result.status) {
        lastStatusRef.current = result.status;
        
        // Update the store with the new status
        dispatch(updateReportStatus({
          reportId: result.id,
          status: result.status,
          downloadUrl: result.downloadUrl,
        }));

        // Call status change callback
        onStatusChange?.(result);

        // Call specific callbacks based on status
        if (result.status === 'completed') {
          onCompleted?.(result);
          stopPolling();
        } else if (result.status === 'failed') {
          onFailed?.(result);
          stopPolling();
        }
      }
    } catch (error) {
      console.error('Failed to poll report status:', error);
      // Don't stop polling on error, just log it
    }
  }, [dispatch, reportId, onStatusChange, onCompleted, onFailed]);

  const startPolling = useCallback(() => {
    if (isPollingRef.current || !enabled) return;
    
    isPollingRef.current = true;
    
    // Poll immediately
    pollReportStatus();
    
    // Set up interval polling
    intervalRef.current = setInterval(pollReportStatus, interval);
  }, [pollReportStatus, interval, enabled]);

  const stopPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
    isPollingRef.current = false;
  }, []);

  // Auto-start polling when enabled
  useEffect(() => {
    if (enabled && reportId) {
      startPolling();
    } else {
      stopPolling();
    }

    return stopPolling;
  }, [enabled, reportId, startPolling, stopPolling]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopPolling();
    };
  }, [stopPolling]);

  return {
    startPolling,
    stopPolling,
    isPolling: isPollingRef.current,
  };
};

// Hook for polling multiple reports
export const useMultipleReportPolling = (
  reportIds: string[],
  options: Omit<UseReportPollingProps, 'reportId'> = {}
) => {
  const dispatch = useAppDispatch();
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const isPollingRef = useRef(false);
  const lastStatusesRef = useRef<Record<string, string>>({});

  const pollAllReports = useCallback(async () => {
    const promises = reportIds.map(async (reportId) => {
      try {
        const result = await dispatch(getReportById(reportId)).unwrap();
        
        // Check if status has changed for this report
        if (lastStatusesRef.current[reportId] !== result.status) {
          lastStatusesRef.current[reportId] = result.status;
          
          // Update the store
          dispatch(updateReportStatus({
            reportId: result.id,
            status: result.status,
            downloadUrl: result.downloadUrl,
          }));

          // Call callbacks
          options.onStatusChange?.(result);
          
          if (result.status === 'completed') {
            options.onCompleted?.(result);
          } else if (result.status === 'failed') {
            options.onFailed?.(result);
          }
        }
        
        return result;
      } catch (error) {
        console.error(`Failed to poll report ${reportId}:`, error);
        return null;
      }
    });

    const results = await Promise.all(promises);
    
    // Stop polling if all reports are completed or failed
    const allFinished = results.every(
      (result: ReportHistory | null) => !result || result.status === 'completed' || result.status === 'failed'
    );
    
    if (allFinished) {
      stopPolling();
    }
  }, [dispatch, reportIds, options]);

  const startPolling = useCallback(() => {
    if (isPollingRef.current || !options.enabled || reportIds.length === 0) return;
    
    isPollingRef.current = true;
    
    // Poll immediately
    pollAllReports();
    
    // Set up interval polling
    intervalRef.current = setInterval(pollAllReports, options.interval || 3000);
  }, [pollAllReports, options.enabled, options.interval, reportIds.length]);

  const stopPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
    isPollingRef.current = false;
  }, []);

  useEffect(() => {
    if (options.enabled !== false && reportIds.length > 0) {
      startPolling();
    } else {
      stopPolling();
    }

    return stopPolling;
  }, [options.enabled, reportIds, startPolling, stopPolling]);

  return {
    startPolling,
    stopPolling,
    isPolling: isPollingRef.current,
  };
};
