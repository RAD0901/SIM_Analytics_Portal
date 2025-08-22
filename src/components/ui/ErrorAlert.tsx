import React from 'react';
import { AlertTriangle, X } from 'lucide-react';
import { cn } from '../../lib/utils';

interface ErrorAlertProps {
  message: string;
  onClose?: () => void;
  className?: string;
}

const ErrorAlert: React.FC<ErrorAlertProps> = ({ 
  message, 
  onClose, 
  className 
}) => {
  return (
    <div className={cn(
      'flex items-center gap-3 p-4 bg-red-50 border border-red-200 rounded-lg text-red-800',
      className
    )}>
      <AlertTriangle className="h-5 w-5 text-red-600 flex-shrink-0" />
      <div className="flex-1">
        <p className="text-sm font-medium">{message}</p>
      </div>
      {onClose && (
        <button
          onClick={onClose}
          className="text-red-600 hover:text-red-800 transition-colors"
        >
          <X className="h-4 w-4" />
        </button>
      )}
    </div>
  );
};

export default ErrorAlert;
