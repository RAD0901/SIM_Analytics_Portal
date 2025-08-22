import React, { useState, useCallback } from 'react';
import { 
  Upload, 
  CheckCircle, 
  AlertTriangle,
  Database,
  Settings,
  Play
} from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';

interface FileUpload {
  file: File | null;
  progress: number;
  status: 'idle' | 'uploading' | 'success' | 'error';
  error?: string;
}

const ImportWizardPage: React.FC = () => {
  const { isDarkMode, selectedProvider } = useTheme();
  const [currentStep, setCurrentStep] = useState(1);
  const [providerFile, setProviderFile] = useState<FileUpload>({ file: null, progress: 0, status: 'idle' });
  const [techToolFile, setTechToolFile] = useState<FileUpload>({ file: null, progress: 0, status: 'idle' });
  const [mergeOption, setMergeOption] = useState<'sim_only' | 'sim_cell'>('sim_cell');

  const steps = [
    { id: 1, name: 'Upload Files', description: `Upload ${selectedProvider} ${selectedProvider === 'MTN' ? 'TNET' : 'SDR'} and TechTool data files` },
    { id: 2, name: 'Configure', description: `Set ${selectedProvider} merge options` },
    { id: 3, name: 'Process', description: 'Execute import and analysis' }
  ];

  const handleFileUpload = useCallback((file: File, type: 'provider' | 'techtool') => {
    const setter = type === 'provider' ? setProviderFile : setTechToolFile;
    
    setter({ file, progress: 0, status: 'uploading' });
    
    // Simulate file upload
    const interval = setInterval(() => {
      setter(prev => {
        if (prev.progress >= 100) {
          clearInterval(interval);
          return { ...prev, status: 'success', progress: 100 };
        }
        return { ...prev, progress: prev.progress + 10 };
      });
    }, 200);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent, type: 'provider' | 'techtool') => {
    e.preventDefault();
    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) {
      handleFileUpload(files[0], type);
    }
  }, [handleFileUpload]);

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>, type: 'provider' | 'techtool') => {
    const files = Array.from(e.target.files || []);
    if (files.length > 0) {
      handleFileUpload(files[0], type);
    }
  }, [handleFileUpload]);

  const canProceedToNext = () => {
    switch (currentStep) {
      case 1:
        return providerFile.status === 'success' && techToolFile.status === 'success';
      case 2:
        return true;
      case 3:
        return false;
      default:
        return false;
    }
  };

  const handleProcessImport = () => {
    alert('Import processing started! This would normally trigger the backend analysis.');
  };

  const FileUploadArea: React.FC<{ 
    type: 'provider' | 'techtool', 
    fileUpload: FileUpload,
    title: string,
    description: string,
    acceptedFormats: string
  }> = ({ type, fileUpload, title, description, acceptedFormats }) => (
    <div className={`border-2 border-dashed rounded-lg p-6 ${
      isDarkMode ? 'border-slate-600' : 'border-slate-300'
    }`}>
      <div
        onDrop={(e) => handleDrop(e, type)}
        onDragOver={(e) => e.preventDefault()}
        className="text-center"
      >
        <div className="mb-4">
          {fileUpload.status === 'success' ? (
            <CheckCircle className={`w-12 h-12 mx-auto ${isDarkMode ? 'text-green-400' : 'text-green-600'}`} />
          ) : fileUpload.status === 'error' ? (
            <AlertTriangle className={`w-12 h-12 mx-auto ${isDarkMode ? 'text-red-400' : 'text-red-600'}`} />
          ) : (
            <Upload className={`w-12 h-12 mx-auto ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`} />
          )}
        </div>
        
        <h3 className={`text-lg font-medium mb-2 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
          {title}
        </h3>
        <p className={`text-sm mb-4 ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
          {description}
        </p>
        
        {fileUpload.file ? (
          <div className="space-y-2">
            <p className={`text-sm font-medium ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
              {fileUpload.file.name}
            </p>
            {fileUpload.status === 'uploading' && (
              <div className={`w-full bg-gray-200 rounded-full h-2 dark:bg-gray-700`}>
                <div 
                  className="bg-teal-600 h-2 rounded-full transition-all duration-300" 
                  style={{ width: `${fileUpload.progress}%` }}
                />
              </div>
            )}
            {fileUpload.status === 'success' && (
              <p className={`text-sm ${isDarkMode ? 'text-green-400' : 'text-green-600'}`}>
                Upload successful
              </p>
            )}
          </div>
        ) : (
          <div>
            <label className={`cursor-pointer inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md ${
              isDarkMode
                ? 'text-white bg-teal-600 hover:bg-teal-700'
                : 'text-white bg-teal-600 hover:bg-teal-700'
            }`}>
              <input
                type="file"
                className="hidden"
                accept={acceptedFormats}
                onChange={(e) => handleFileSelect(e, type)}
              />
              Choose File
            </label>
            <p className={`text-xs mt-2 ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>
              or drag and drop
            </p>
            <p className={`text-xs ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>
              {acceptedFormats}
            </p>
          </div>
        )}
      </div>
    </div>
  );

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
          <div className="flex items-center space-x-3">
            <Database className={`w-8 h-8 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
            <div>
              <h1 className={`text-2xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Import {selectedProvider} Data
              </h1>
              <p className={`${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                Upload and process {selectedProvider} {selectedProvider === 'MTN' ? 'TNET' : 'SDR'} and TechTool data files
              </p>
            </div>
          </div>
        </div>

        {/* Progress Steps */}
        <div className={`cryptix-card rounded-xl p-6 ${
          isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
        } backdrop-blur-sm border ${
          isDarkMode ? 'border-slate-700' : 'border-slate-200'
        }`}>
          <nav>
            <ol className="flex items-center">
              {steps.map((step, index) => (
                <li key={step.id} className={`${index !== steps.length - 1 ? 'flex-1' : ''} flex items-center`}>
                  <div className="flex items-center">
                    <div className={`flex items-center justify-center w-8 h-8 rounded-full border-2 ${
                      currentStep >= step.id
                        ? isDarkMode
                          ? 'bg-teal-600 border-teal-600 text-white'
                          : 'bg-teal-600 border-teal-600 text-white'
                        : isDarkMode
                          ? 'border-slate-600 text-slate-400'
                          : 'border-slate-300 text-slate-500'
                    }`}>
                      {currentStep > step.id ? (
                        <CheckCircle className="w-5 h-5" />
                      ) : (
                        <span className="text-sm font-medium">{step.id}</span>
                      )}
                    </div>
                    <div className="ml-3">
                      <p className={`text-sm font-medium ${
                        currentStep >= step.id
                          ? isDarkMode ? 'text-white' : 'text-slate-900'
                          : isDarkMode ? 'text-slate-400' : 'text-slate-500'
                      }`}>
                        {step.name}
                      </p>
                      <p className={`text-xs ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>
                        {step.description}
                      </p>
                    </div>
                  </div>
                  {index !== steps.length - 1 && (
                    <div className={`flex-1 h-0.5 mx-4 ${
                      currentStep > step.id
                        ? isDarkMode ? 'bg-teal-600' : 'bg-teal-600'
                        : isDarkMode ? 'bg-slate-600' : 'bg-slate-300'
                    }`} />
                  )}
                </li>
              ))}
            </ol>
          </nav>
        </div>

        {/* Step Content */}
        <div className={`cryptix-card rounded-xl p-6 ${
          isDarkMode ? 'bg-slate-800/90' : 'bg-white/90'
        } backdrop-blur-sm border ${
          isDarkMode ? 'border-slate-700' : 'border-slate-200'
        }`}>
          {currentStep === 1 && (
            <div className="space-y-6">
              <h2 className={`text-xl font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Upload {selectedProvider} Data Files
              </h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <FileUploadArea
                  type="provider"
                  fileUpload={providerFile}
                  title={`${selectedProvider} ${selectedProvider === 'MTN' ? 'TNET' : 'SDR'} Data`}
                  description={`Upload ${selectedProvider} ${selectedProvider === 'MTN' ? 'TNET' : 'SDR'} Excel file`}
                  acceptedFormats=".xlsx, .xls"
                />
                
                <FileUploadArea
                  type="techtool"
                  fileUpload={techToolFile}
                  title={`TechTool Data (${selectedProvider})`}
                  description={`Upload TechTool CSV export for ${selectedProvider} analysis`}
                  acceptedFormats=".csv"
                />
              </div>
            </div>
          )}

          {currentStep === 2 && (
            <div className="space-y-6">
              <h2 className={`text-xl font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Configure {selectedProvider} Import Settings
              </h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className={`block text-sm font-medium mb-2 ${
                    isDarkMode ? 'text-slate-300' : 'text-slate-700'
                  }`}>
                    Provider Type
                  </label>
                  <select
                    value={selectedProvider}
                    disabled
                    className={`w-full px-3 py-2 border rounded-lg ${
                      isDarkMode 
                        ? 'bg-slate-600 border-slate-500 text-slate-300' 
                        : 'bg-slate-100 border-slate-300 text-slate-600'
                    } cursor-not-allowed`}
                  >
                    <option value={selectedProvider}>
                      {selectedProvider} {selectedProvider === 'MTN' ? 'TNET' : 'SDR'}
                    </option>
                  </select>
                  <p className={`text-xs mt-1 ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>
                    Determined by your login profile
                  </p>
                </div>
                
                <div>
                  <label className={`block text-sm font-medium mb-2 ${
                    isDarkMode ? 'text-slate-300' : 'text-slate-700'
                  }`}>
                    Merge Option
                  </label>
                  <select
                    value={mergeOption}
                    onChange={(e) => setMergeOption(e.target.value as 'sim_only' | 'sim_cell')}
                    className={`w-full px-3 py-2 border rounded-lg ${
                      isDarkMode 
                        ? 'bg-slate-700 border-slate-600 text-white' 
                        : 'bg-white border-slate-300 text-slate-900'
                    } focus:ring-2 focus:ring-teal-500 focus:border-teal-500`}
                  >
                    <option value="sim_cell">SIM + Cell Number (Recommended)</option>
                    <option value="sim_only">SIM Number Only</option>
                  </select>
                  <p className={`text-sm mt-1 ${isDarkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                    {mergeOption === 'sim_cell' 
                      ? 'Match using both SIM and Cell numbers for complete accuracy'
                      : 'Match using SIM numbers only (may have duplicates)'}
                  </p>
                </div>
              </div>
            </div>
          )}

          {currentStep === 3 && (
            <div className="space-y-6 text-center">
              <h2 className={`text-xl font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                Ready to Process
              </h2>
              
              <div className={`max-w-md mx-auto p-6 rounded-lg ${
                isDarkMode ? 'bg-slate-700' : 'bg-slate-50'
              }`}>
                <Settings className={`w-12 h-12 mx-auto mb-4 ${isDarkMode ? 'text-teal-400' : 'text-teal-600'}`} />
                <p className={`text-sm mb-4 ${isDarkMode ? 'text-slate-300' : 'text-slate-700'}`}>
                  Provider: <strong>{selectedProvider} {selectedProvider === 'MTN' ? 'TNET' : 'SDR'}</strong><br />
                  Merge Option: <strong>{mergeOption === 'sim_cell' ? 'SIM + Cell Number' : 'SIM Number Only'}</strong><br />
                  Files: <strong>2 uploaded</strong>
                </p>
                
                <button
                  onClick={handleProcessImport}
                  className={`flex items-center justify-center space-x-2 w-full px-6 py-3 rounded-lg font-medium ${
                    isDarkMode
                      ? 'bg-teal-600 hover:bg-teal-700 text-white'
                      : 'bg-teal-600 hover:bg-teal-700 text-white'
                  }`}
                >
                  <Play className="w-4 h-4" />
                  <span>Start Processing</span>
                </button>
              </div>
            </div>
          )}

          {/* Navigation Buttons */}
          <div className="flex justify-between mt-8">
            <button
              onClick={() => setCurrentStep(Math.max(1, currentStep - 1))}
              disabled={currentStep === 1}
              className={`px-4 py-2 text-sm font-medium rounded-lg ${
                currentStep === 1
                  ? isDarkMode ? 'text-slate-500 cursor-not-allowed' : 'text-slate-400 cursor-not-allowed'
                  : isDarkMode ? 'text-slate-300 hover:text-white' : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Previous
            </button>
            
            <button
              onClick={() => setCurrentStep(Math.min(3, currentStep + 1))}
              disabled={!canProceedToNext()}
              className={`px-4 py-2 text-sm font-medium rounded-lg ${
                canProceedToNext()
                  ? isDarkMode
                    ? 'bg-teal-600 hover:bg-teal-700 text-white'
                    : 'bg-teal-600 hover:bg-teal-700 text-white'
                  : isDarkMode 
                    ? 'bg-slate-700 text-slate-500 cursor-not-allowed' 
                    : 'bg-slate-200 text-slate-400 cursor-not-allowed'
              }`}
            >
              {currentStep === 3 ? 'Complete' : 'Next'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ImportWizardPage;
