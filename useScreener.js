// hooks/useScreener.js — Screener API hook
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { useState, useCallback } from 'react';

const API = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const useScreener = () => {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error,   setError]   = useState(null);

  const runScreener = useCallback(async (filters) => {
    setLoading(true);
    setError(null);
    try {
      // Remove empty values before sending
      const cleaned = Object.fromEntries(
        Object.entries(filters).filter(([, v]) => v !== '' && v !== null && v !== undefined)
      );
      const res  = await fetch(`${API}/api/screener/run`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(cleaned),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Screener failed');
      setResults(data.results || []);
    } catch (err) {
      setError(err.message);
      setResults([]);
    } finally {
      setLoading(false);
    }
  }, []);

  const runPreset = useCallback(async (preset) => {
    setLoading(true);
    setError(null);
    try {
      const res  = await fetch(`${API}/api/screener/presets/${preset}`);
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Preset failed');
      setResults(data.results || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const exportCSV = useCallback(async (filters) => {
    const res = await fetch(`${API}/api/screener/export`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify(filters),
    });
    const blob = await res.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href     = url;
    a.download = 'screener_results.csv';
    a.click();
    URL.revokeObjectURL(url);
  }, []);

  return { results, loading, error, runScreener, runPreset, exportCSV };
};
