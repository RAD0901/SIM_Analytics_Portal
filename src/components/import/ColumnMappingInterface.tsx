import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Badge } from '../ui/badge';
import { Alert, AlertDescription } from '../ui/alert';
import { CheckCircle, AlertCircle, ArrowRight, RotateCcw } from 'lucide-react';
import { ColumnMapping, ImportMapping, ImportBatch } from '../../types';
import { importAPI } from '../../services/api';
import { useProviderColors } from '../../contexts/ThemeContext';

interface ColumnMappingInterfaceProps {
  batch: ImportBatch;
  onMappingComplete: (mapping: ImportMapping) => void;
  onCancel: () => void;
  className?: string;
}

// Predefined field mappings for different data types
const FIELD_MAPPINGS = {
  provider: [
    { key: 'sim_number', label: 'SIM Number', required: true, dataType: 'string' as const },
    { key: 'cell_number', label: 'Cell Number', required: true, dataType: 'string' as const },
    { key: 'provider', label: 'Provider', required: true, dataType: 'string' as const },
    { key: 'status', label: 'Status', required: false, dataType: 'string' as const },
    { key: 'date_added', label: 'Date Added', required: false, dataType: 'date' as const },
    { key: 'date_removed', label: 'Date Removed', required: false, dataType: 'date' as const },
    { key: 'cost', label: 'Monthly Cost', required: false, dataType: 'number' as const },
  ],
  techtool: [
    { key: 'sim_number', label: 'SIM Number', required: true, dataType: 'string' as const },
    { key: 'cell_number', label: 'Cell Number', required: true, dataType: 'string' as const },
    { key: 'status', label: 'Status', required: true, dataType: 'string' as const },
    { key: 'customer', label: 'Customer', required: true, dataType: 'string' as const },
    { key: 'date_added', label: 'Date Added', required: false, dataType: 'date' as const },
    { key: 'date_removed', label: 'Date Removed', required: false, dataType: 'date' as const },
    { key: 'location', label: 'Location', required: false, dataType: 'string' as const },
    { key: 'department', label: 'Department', required: false, dataType: 'string' as const },
  ],
};

export const ColumnMappingInterface: React.FC<ColumnMappingInterfaceProps> = ({
  batch,
  onMappingComplete,
  onCancel,
  className = '',
}) => {
  const [sourceColumns, setSourceColumns] = useState<string[]>([]);
  const [mappings, setMappings] = useState<ColumnMapping[]>([]);
  const [isValidating, setIsValidating] = useState(false);
  const [validationResult, setValidationResult] = useState<{ isValid: boolean; errors?: string[] } | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const colors = useProviderColors();

  const targetFields = FIELD_MAPPINGS[batch.type] || [];

  // Load source columns (this would come from the uploaded file)
  useEffect(() => {
    const loadSourceColumns = async () => {
      try {
        // In a real implementation, this would fetch the columns from the uploaded file
        // For now, we'll simulate some sample columns
        const sampleColumns = batch.type === 'provider'
          ? ['SIM_NUMBER', 'CELL_NUMBER', 'PROVIDER_NAME', 'STATUS', 'ACTIVATION_DATE', 'MONTHLY_COST']
          : ['SIM_NUM', 'CELL_NUM', 'DEVICE_STATUS', 'CUSTOMER_NAME', 'INSTALL_DATE', 'LOCATION', 'DEPT'];
        
        setSourceColumns(sampleColumns);
        
        // Initialize mappings with smart defaults
        const initialMappings: ColumnMapping[] = targetFields.map(field => {
          const smartMatch = findSmartMatch(field.key, sampleColumns);
          return {
            sourceColumn: smartMatch || '',
            targetField: field.key,
            required: field.required,
            dataType: field.dataType,
          };
        });
        
        setMappings(initialMappings);
      } catch (error) {
        console.error('Failed to load source columns:', error);
      } finally {
        setIsLoading(false);
      }
    };

    loadSourceColumns();
  }, [batch]);

  // Smart matching algorithm
  const findSmartMatch = useCallback((targetField: string, columns: string[]): string | null => {
    const matchingRules: Record<string, string[]> = {
      sim_number: ['sim_number', 'sim_num', 'sim', 'simcard', 'sim_card'],
      cell_number: ['cell_number', 'cell_num', 'cell', 'phone', 'mobile', 'msisdn'],
      provider: ['provider', 'provider_name', 'network', 'carrier', 'operator'],
      status: ['status', 'state', 'condition', 'device_status'],
      customer: ['customer', 'customer_name', 'client', 'user', 'user_name'],
      date_added: ['date_added', 'created_date', 'activation_date', 'install_date', 'start_date'],
      date_removed: ['date_removed', 'end_date', 'deactivation_date', 'removal_date'],
      cost: ['cost', 'monthly_cost', 'price', 'amount', 'fee'],
      location: ['location', 'site', 'address', 'building'],
      department: ['department', 'dept', 'division', 'team'],
    };

    const patterns = matchingRules[targetField] || [];
    
    for (const pattern of patterns) {
      const match = columns.find(col => 
        col.toLowerCase().replace(/[_\s-]/g, '').includes(pattern.replace(/[_\s-]/g, ''))
      );
      if (match) return match;
    }

    return null;
  }, []);

  const updateMapping = useCallback((targetField: string, sourceColumn: string) => {
    setMappings(prev => 
      prev.map(mapping => 
        mapping.targetField === targetField 
          ? { ...mapping, sourceColumn }
          : mapping
      )
    );
    setValidationResult(null); // Clear validation when mappings change
  }, []);

  const validateMappings = useCallback(async () => {
    setIsValidating(true);
    
    try {
      const importMapping: ImportMapping = {
        fileName: batch.fileName,
        columns: mappings,
        mergeOption: 'sim-and-cell',
        provider: batch.provider,
      };

      const result = await importAPI.validateMapping(batch.id, importMapping);
      setValidationResult(result);
    } catch (error: any) {
      setValidationResult({
        isValid: false,
        errors: [error.message || 'Validation failed'],
      });
    } finally {
      setIsValidating(false);
    }
  }, [batch.id, mappings, batch.fileName, batch.provider]);

  const handleConfirm = useCallback(() => {
    const importMapping: ImportMapping = {
      fileName: batch.fileName,
      columns: mappings,
      mergeOption: 'sim-and-cell',
      provider: batch.provider,
    };
    
    onMappingComplete(importMapping);
  }, [mappings, batch.fileName, batch.provider, onMappingComplete]);

  const resetMappings = useCallback(() => {
    const resetMappings: ColumnMapping[] = targetFields.map(field => ({
      sourceColumn: '',
      targetField: field.key,
      required: field.required,
      dataType: field.dataType,
    }));
    setMappings(resetMappings);
    setValidationResult(null);
  }, [targetFields]);

  const isValid = mappings.every(mapping => 
    !mapping.required || mapping.sourceColumn
  );

  if (isLoading) {
    return (
      <Card className={className}>
        <CardContent className="p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading column information...</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Header */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ArrowRight className="h-5 w-5" style={{ color: colors.primary }} />
            Map Columns for {batch.fileName}
          </CardTitle>
          <p className="text-gray-600">
            Map the columns from your file to the required fields. Required fields must be mapped.
          </p>
        </CardHeader>
      </Card>

      {/* Column Mappings */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>Column Mappings</CardTitle>
            <Button variant="outline" onClick={resetMappings} className="flex items-center gap-2">
              <RotateCcw className="h-4 w-4" />
              Reset
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {mappings.map((mapping) => {
              const field = targetFields.find(f => f.key === mapping.targetField);
              if (!field) return null;

              return (
                <div
                  key={mapping.targetField}
                  className="flex items-center gap-4 p-4 border rounded-lg"
                >
                  {/* Target Field */}
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <h4 className="font-medium">{field.label}</h4>
                      {field.required && (
                        <Badge variant="destructive" className="text-xs">Required</Badge>
                      )}
                      <Badge variant="secondary" className="text-xs">
                        {field.dataType}
                      </Badge>
                    </div>
                  </div>

                  {/* Arrow */}
                  <ArrowRight className="h-5 w-5 text-gray-400" />

                  {/* Source Column Selection */}
                  <div className="flex-1">
                    <Select
                      value={mapping.sourceColumn}
                      onValueChange={(value) => updateMapping(mapping.targetField, value)}
                    >
                      <SelectTrigger className={
                        field.required && !mapping.sourceColumn
                          ? 'border-red-300 focus:border-red-500'
                          : ''
                      }>
                        <SelectValue placeholder="Select source column" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="">-- Skip this field --</SelectItem>
                        {sourceColumns.map((column) => (
                          <SelectItem key={column} value={column}>
                            {column}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  {/* Status Indicator */}
                  <div className="w-6">
                    {mapping.sourceColumn ? (
                      <CheckCircle className="h-5 w-5 text-green-500" />
                    ) : field.required ? (
                      <AlertCircle className="h-5 w-5 text-red-500" />
                    ) : (
                      <div className="h-5 w-5" />
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>

      {/* Validation Results */}
      {validationResult && (
        <Card>
          <CardContent className="p-4">
            {validationResult.isValid ? (
              <Alert>
                <CheckCircle className="h-4 w-4" />
                <AlertDescription>
                  Column mapping is valid! Ready to proceed with import.
                </AlertDescription>
              </Alert>
            ) : (
              <Alert variant="destructive">
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>
                  <div>
                    <p className="font-medium mb-2">Validation errors:</p>
                    <ul className="list-disc list-inside space-y-1">
                      {validationResult.errors?.map((error, index) => (
                        <li key={index} className="text-sm">{error}</li>
                      ))}
                    </ul>
                  </div>
                </AlertDescription>
              </Alert>
            )}
          </CardContent>
        </Card>
      )}

      {/* Actions */}
      <Card>
        <CardContent className="p-4">
          <div className="flex items-center justify-between">
            <Button variant="outline" onClick={onCancel}>
              Cancel
            </Button>
            
            <div className="flex items-center gap-3">
              <Button
                variant="outline"
                onClick={validateMappings}
                disabled={!isValid || isValidating}
                className="flex items-center gap-2"
              >
                {isValidating ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-500" />
                    Validating...
                  </>
                ) : (
                  'Validate Mapping'
                )}
              </Button>
              
              <Button
                onClick={handleConfirm}
                disabled={!isValid || !validationResult?.isValid}
                style={{ backgroundColor: colors.primary }}
                className="flex items-center gap-2"
              >
                <CheckCircle className="h-4 w-4" />
                Confirm Import
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
