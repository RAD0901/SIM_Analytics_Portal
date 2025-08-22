import React, { useCallback, useState, useRef, useEffect } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, X, FileText, AlertCircle, CheckCircle, RefreshCw } from 'lucide-react';
import { Button } from '../ui/button';
import { Card, CardContent } from '../ui/card';
import { Progress } from '../ui/progress';
import { Alert, AlertDescription } from '../ui/alert';
import { importAPI } from '../../services/api';
import { FileUploadProgress, UploadResponse } from '../../types';
import config from '../../config/environment';
import { useProviderColors } from '../../contexts/ThemeContext';

interface FileUploadComponentProps {
  onUploadComplete: (response: UploadResponse) => void;
  onUploadError: (error: string) => void;
  uploadType: 'provider' | 'techtool';
  provider?: 'MTN' | 'Vodacom';
  disabled?: boolean;
  className?: string;
}

interface UploadingFile {
  file: File;
  id: string;
  progress: FileUploadProgress;
  status: 'uploading' | 'completed' | 'error';
  error?: string;
  response?: UploadResponse;
}

export const FileUploadComponent: React.FC<FileUploadComponentProps> = ({
  onUploadComplete,
  onUploadError,
  uploadType,
  provider,
  disabled = false,
  className = '',
}) => {
  const [uploadingFiles, setUploadingFiles] = useState<UploadingFile[]>([]);
  const [dragActive, setDragActive] = useState(false);
  const colors = useProviderColors();
  const abortControllersRef = useRef<Map<string, AbortController>>(new Map());

  const validateFile = useCallback((file: File): string | null => {
    // Check file size
    if (file.size > config.upload.maxFileSize) {
      return `File size must be less than ${Math.round(config.upload.maxFileSize / 1024 / 1024)}MB`;
    }

    // Check file type
    const fileExtension = '.' + file.name.split('.').pop()?.toLowerCase();
    if (!config.upload.allowedFileTypes.includes(fileExtension)) {
      return `File type not supported. Allowed types: ${config.upload.allowedFileTypes.join(', ')}`;
    }

    return null;
  }, []);

  const uploadFile = useCallback(async (file: File) => {
    const validation = validateFile(file);
    if (validation) {
      onUploadError(validation);
      return;
    }

    const fileId = `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
    const abortController = new AbortController();
    abortControllersRef.current.set(fileId, abortController);

    const uploadingFile: UploadingFile = {
      file,
      id: fileId,
      progress: { loaded: 0, total: file.size, percentage: 0 },
      status: 'uploading',
    };

    setUploadingFiles(prev => [...prev, uploadingFile]);

    try {
      const response = await importAPI.uploadFile(
        file,
        uploadType,
        provider,
        (progress) => {
          setUploadingFiles(prev =>
            prev.map(f =>
              f.id === fileId
                ? { ...f, progress }
                : f
            )
          );
        }
      );

      setUploadingFiles(prev =>
        prev.map(f =>
          f.id === fileId
            ? { ...f, status: 'completed', response }
            : f
        )
      );

      onUploadComplete(response);
    } catch (error: any) {
      const errorMessage = error.message || 'Upload failed';
      
      setUploadingFiles(prev =>
        prev.map(f =>
          f.id === fileId
            ? { ...f, status: 'error', error: errorMessage }
            : f
        )
      );

      onUploadError(errorMessage);
    } finally {
      abortControllersRef.current.delete(fileId);
    }
  }, [uploadType, provider, validateFile, onUploadComplete, onUploadError]);

  const cancelUpload = useCallback((fileId: string) => {
    const controller = abortControllersRef.current.get(fileId);
    if (controller) {
      controller.abort();
      abortControllersRef.current.delete(fileId);
    }

    setUploadingFiles(prev => prev.filter(f => f.id !== fileId));
  }, []);

  const retryUpload = useCallback((fileId: string) => {
    const file = uploadingFiles.find(f => f.id === fileId);
    if (file) {
      // Remove the failed upload
      setUploadingFiles(prev => prev.filter(f => f.id !== fileId));
      // Retry with a new upload
      uploadFile(file.file);
    }
  }, [uploadingFiles, uploadFile]);

  const clearCompleted = useCallback(() => {
    setUploadingFiles(prev => prev.filter(f => f.status === 'uploading'));
  }, []);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    acceptedFiles.forEach(uploadFile);
  }, [uploadFile]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    disabled,
    multiple: false, // Only allow one file at a time for simplicity
    accept: {
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
      'text/csv': ['.csv'],
    },
    maxSize: config.upload.maxFileSize,
    onDragEnter: () => setDragActive(true),
    onDragLeave: () => setDragActive(false),
  });

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      abortControllersRef.current.forEach(controller => controller.abort());
      abortControllersRef.current.clear();
    };
  }, []);

  const getStatusIcon = (status: UploadingFile['status']) => {
    switch (status) {
      case 'uploading':
        return <RefreshCw className="h-4 w-4 animate-spin" style={{ color: colors.primary }} />;
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'error':
        return <AlertCircle className="h-4 w-4 text-red-500" />;
      default:
        return null;
    }
  };

  const getUploadTypeText = () => {
    if (uploadType === 'provider') {
      return provider ? `${provider} Provider Data` : 'Provider Data';
    }
    return 'TechTool Data';
  };

  return (
    <div className={`space-y-4 ${className}`}>
      {/* Upload Area */}
      <Card className={`border-2 border-dashed transition-colors ${
        isDragActive || dragActive
          ? 'border-blue-500 bg-blue-50'
          : 'border-gray-300 hover:border-gray-400'
      } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}>
        <CardContent className="p-8">
          <div
            {...getRootProps()}
            className="flex flex-col items-center justify-center text-center space-y-4"
          >
            <input {...getInputProps()} />
            
            <div className="p-4 rounded-full bg-gray-100">
              <Upload 
                className="h-8 w-8 text-gray-600" 
                style={{ color: isDragActive ? colors.primary : undefined }}
              />
            </div>
            
            <div>
              <h3 className="text-lg font-semibold text-gray-900">
                Upload {getUploadTypeText()}
              </h3>
              <p className="text-sm text-gray-600 mt-1">
                {isDragActive
                  ? 'Drop the file here...'
                  : 'Drag and drop a file here, or click to select'}
              </p>
              <p className="text-xs text-gray-500 mt-2">
                Supports: {config.upload.allowedFileTypes.join(', ')} 
                (Max {Math.round(config.upload.maxFileSize / 1024 / 1024)}MB)
              </p>
            </div>

            {!disabled && (
              <Button
                type="button"
                variant="outline"
                style={{ borderColor: colors.primary, color: colors.primary }}
                className="hover:bg-opacity-10"
                onClick={(e) => {
                  e.stopPropagation();
                  const input = document.createElement('input');
                  input.type = 'file';
                  input.accept = config.upload.allowedFileTypes.join(',');
                  input.onchange = (e) => {
                    const file = (e.target as HTMLInputElement).files?.[0];
                    if (file) uploadFile(file);
                  };
                  input.click();
                }}
              >
                Choose File
              </Button>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Upload Progress */}
      {uploadingFiles.length > 0 && (
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between mb-4">
              <h4 className="font-semibold text-gray-900">Upload Progress</h4>
              {uploadingFiles.some(f => f.status === 'completed') && (
                <Button variant="ghost" size="sm" onClick={clearCompleted}>
                  Clear Completed
                </Button>
              )}
            </div>

            <div className="space-y-3">
              {uploadingFiles.map((file) => (
                <div key={file.id} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <FileText className="h-4 w-4 text-gray-500" />
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-gray-900 truncate">
                          {file.file.name}
                        </p>
                        <p className="text-xs text-gray-500">
                          {(file.file.size / 1024 / 1024).toFixed(2)} MB
                        </p>
                      </div>
                    </div>

                    <div className="flex items-center space-x-2">
                      {getStatusIcon(file.status)}
                      
                      {file.status === 'uploading' && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => cancelUpload(file.id)}
                        >
                          <X className="h-4 w-4" />
                        </Button>
                      )}
                      
                      {file.status === 'error' && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => retryUpload(file.id)}
                        >
                          <RefreshCw className="h-4 w-4" />
                        </Button>
                      )}
                    </div>
                  </div>

                  {file.status === 'uploading' && (
                    <div className="space-y-1">
                      <Progress 
                        value={file.progress.percentage} 
                        className="h-2"
                        style={{ 
                          '--progress-foreground': colors.primary 
                        } as React.CSSProperties}
                      />
                      <div className="flex justify-between text-xs text-gray-500">
                        <span>{file.progress.percentage}%</span>
                        <span>
                          {(file.progress.loaded / 1024 / 1024).toFixed(1)}MB / 
                          {(file.progress.total / 1024 / 1024).toFixed(1)}MB
                        </span>
                      </div>
                    </div>
                  )}

                  {file.status === 'error' && file.error && (
                    <Alert variant="destructive">
                      <AlertCircle className="h-4 w-4" />
                      <AlertDescription>{file.error}</AlertDescription>
                    </Alert>
                  )}

                  {file.status === 'completed' && file.response && (
                    <Alert>
                      <CheckCircle className="h-4 w-4" />
                      <AlertDescription>
                        Upload completed! {file.response.recordCount} records imported.
                        Batch ID: {file.response.batchId}
                      </AlertDescription>
                    </Alert>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};
