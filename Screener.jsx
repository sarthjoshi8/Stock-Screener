// pages/Screener.jsx — Stock screener page with filter panel
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { useState } from 'react';
import { useScreener }   from '../hooks/useScreener';
import ScreenerTable     from '../components/ScreenerTable';

const PRESETS = [
  { id: 'oversold',   label: '📉 Oversold (RSI < 30)', desc: 'Potential buy signals' },
  { id: 'momentum',   label: '🚀 Momentum',             desc: 'Above 50 & 200-day MA' },
  { id: 'value',      label: '💰 Value Stocks',          desc: 'Low P/E, large cap'    },
  { id: 'tech',       label: '💻 Tech Above MA',         desc: 'Tech sector, above SMA50' },
  { id: 'large_cap',  label: '🏦 Large Cap',             desc: 'Market cap > $100B'    },
];

const SECTORS = ['Technology', 'Healthcare', 'Finance', 'Consumer Cyclical',
                 'Energy', 'Industrials', 'Materials', 'Utilities'];

export default function Screener() {
  const { results, loading, error, runScreener, runPreset, exportCSV } = useScreener();
  const [filters, setFilters] = useState({});
  const [activePreset, setActivePreset] = useState(null);

  const set = (key, val) => setFilters(f => ({ ...f, [key]: val === '' ? undefined : Number(val) || val }));

  const handleRunScreener = () => {
    setActivePreset(null);
    runScreener(filters);
  };

  const handlePreset = (preset) => {
    setActivePreset(preset);
    setFilters({});
    runPreset(preset);
  };

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">🔍 Stock Screener</h1>
          <p className="text-gray-400 text-sm mt-1">Filter stocks by price, fundamentals, and technical indicators</p>
        </div>
        {results.length > 0 && (
          <button onClick={() => exportCSV(filters)}
                  className="px-4 py-2 border border-gray-300 rounded-lg text-sm text-gray-600 hover:bg-gray-50 transition">
            ↓ Export CSV
          </button>
        )}
      </div>

      {/* Preset buttons */}
      <div className="flex flex-wrap gap-2 mb-6">
        {PRESETS.map(p => (
          <button key={p.id} onClick={() => handlePreset(p.id)}
                  className={`px-4 py-2 rounded-xl text-sm font-medium transition
                             ${activePreset === p.id
                               ? 'bg-blue-600 text-white shadow'
                               : 'bg-white border border-gray-200 text-gray-700 hover:border-blue-300'}`}
                  title={p.desc}>
            {p.label}
          </button>
        ))}
      </div>

      {/* Filter panel */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 mb-6">
        <h2 className="text-sm font-semibold text-gray-600 uppercase tracking-wide mb-4">Custom Filters</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { key:'min_price',  label:'Min Price ($)',   type:'number' },
            { key:'max_price',  label:'Max Price ($)',   type:'number' },
            { key:'max_pe',     label:'Max P/E Ratio',   type:'number' },
            { key:'min_market_cap', label:'Min Mkt Cap ($B)', type:'number' },
            { key:'min_rsi',    label:'Min RSI',         type:'number' },
            { key:'max_rsi',    label:'Max RSI',         type:'number' },
            { key:'min_volume', label:'Min Volume',      type:'number' },
            { key:'min_change_pct', label:'Min Change %', type:'number' },
          ].map(({ key, label, type }) => (
            <div key={key}>
              <label className="block text-xs text-gray-500 mb-1">{label}</label>
              <input type={type} placeholder="Any"
                     onChange={e => set(key, e.target.value)}
                     className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm
                                focus:outline-none focus:ring-2 focus:ring-blue-500" />
            </div>
          ))}

          <div>
            <label className="block text-xs text-gray-500 mb-1">Sector</label>
            <select onChange={e => set('sector', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm
                               focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option value="">All Sectors</option>
              {SECTORS.map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>

          <div className="flex flex-col gap-2 justify-end">
            <label className="flex items-center gap-2 text-sm text-gray-600 cursor-pointer">
              <input type="checkbox" onChange={e => set('above_sma_50', e.target.checked || undefined)}
                     className="rounded" />
              Above 50-day MA
            </label>
            <label className="flex items-center gap-2 text-sm text-gray-600 cursor-pointer">
              <input type="checkbox" onChange={e => set('above_sma_200', e.target.checked || undefined)}
                     className="rounded" />
              Above 200-day MA
            </label>
          </div>
        </div>

        <button onClick={handleRunScreener} disabled={loading}
                className="mt-6 px-6 py-2.5 bg-blue-600 text-white font-semibold rounded-xl
                           hover:bg-blue-700 disabled:opacity-60 transition">
          {loading ? 'Scanning...' : `Run Screener`}
        </button>
      </div>

      {error && <p className="text-red-500 text-sm mb-4">{error}</p>}

      {results.length > 0 && (
        <div>
          <p className="text-sm text-gray-500 mb-3">
            Found <span className="font-semibold text-gray-800">{results.length}</span> matching stocks
          </p>
          <ScreenerTable results={results} />
        </div>
      )}
    </div>
  );
}
