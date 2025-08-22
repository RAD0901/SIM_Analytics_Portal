import { useState, useEffect } from 'react';
import { standardRatesAPI } from '../services/api';
import { StandardRate, StandardRateCreate, StandardRateUpdate } from '../types';

export const useStandardRates = () => {
  const [rates, setRates] = useState<StandardRate[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchRates = async () => {
    try {
      setLoading(true);
      setError(null);
      console.log('🔄 Fetching standard rates...');
      const data = await standardRatesAPI.getRates();
      console.log('✅ Standard rates fetched successfully:', data);
      setRates(data);
    } catch (err: any) {
      console.error('❌ Failed to fetch standard rates:', err);
      setError(err.message || 'Failed to fetch standard rates');
    } finally {
      setLoading(false);
    }
  };

  const createRate = async (rateData: StandardRateCreate) => {
    try {
      setError(null);
      const newRate = await standardRatesAPI.createRate(rateData);
      setRates(prev => [...prev, newRate]);
      return newRate;
    } catch (err: any) {
      setError(err.message || 'Failed to create standard rate');
      throw err;
    }
  };

  const updateRate = async (rateId: string, rateData: StandardRateUpdate) => {
    try {
      setError(null);
      const updatedRate = await standardRatesAPI.updateRate(rateId, rateData);
      setRates(prev => prev.map(rate => 
        rate.id === rateId ? updatedRate : rate
      ));
      return updatedRate;
    } catch (err: any) {
      setError(err.message || 'Failed to update standard rate');
      throw err;
    }
  };

  const deleteRate = async (rateId: string) => {
    try {
      setError(null);
      await standardRatesAPI.deleteRate(rateId);
      setRates(prev => prev.filter(rate => rate.id !== rateId));
    } catch (err: any) {
      setError(err.message || 'Failed to delete standard rate');
      throw err;
    }
  };

  useEffect(() => {
    fetchRates();
  }, []);

  return {
    rates,
    loading,
    error,
    fetchRates,
    createRate,
    updateRate,
    deleteRate
  };
};
