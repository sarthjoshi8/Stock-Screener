// components/ScreenerTable.jsx — Sortable screener results table
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { useState } from 'react';
import { formatPrice, formatMarketCap, formatPE, rsiColor } from '../utils/formatters';

const COLUMNS = [
  { key: 'symbol',     label: 'Symbol',     sortable: true  },
  { key: 'name',       label: 'Name',       sortable: false },
  { key: 'price',      label: 'Price',      sortable: true  },
  { key: 'change_pct', label: 'Change %',   sortable: true  },
  { key: 'market_cap', label: 'Mkt Cap',    sortable: true  },
  { key: 'pe_ratio',   label: 'P/E',        sortable: true  },
  { key: 'rsi_14',     label: 'RSI 14',     sortable: true  },
  { key: 'sector',     label: 'Sector',     sortable: false },
];

export default function ScreenerTable({ results = [], onSelectSymbol }) {
  const [sortKey, setSortKey] = useState('market_cap');
  const [sortAsc, setSortAsc] = useState(false);

  const handleSort = (key) => {
    if (sortKey === key) setSortAsc(a => !a);
    else { setSortKey(key); setSortAsc(false); }
  };

  const sorted = [...results].sort((a, b) => {
    const va = a[sortKey] ?? (sortAsc ? Infinity : -Infinity);
    const vb = b[sortKey] ?? (sortAsc ? Infinity : -Infinity);
    if (typeof va === 'string') return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
    return sortAsc ? va - vb : vb - va;
  });

  if (results.length === 0) {
    return (
      <div className="text-center py-16 text-gray-400">
        <p className="text-4xl mb-3">🔍</p>
        <p>No stocks match your filters. Try adjusting the criteria.</p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-gray-100">
      <table className="w-full text-sm">
        <thead className="bg-gray-50 border-b border-gray-200">
          <tr>
            {COLUMNS.map(col => (
              <th key={col.key}
                  className={`px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide
                             ${col.sortable ? 'cursor-pointer hover:text-gray-800 select-none' : ''}`}
                  onClick={() => col.sortable && handleSort(col.key)}>
                {col.label}
                {col.sortable && sortKey === col.key && (
                  <span className="ml-1">{sortAsc ? '↑' : '↓'}</span>
                )}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-50">
          {sorted.map(stock => (
            <tr key={stock.symbol}
                className="hover:bg-blue-50 cursor-pointer transition-colors"
                onClick={() => onSelectSymbol?.(stock.symbol)}>
              <td className="px-4 py-3 font-bold text-blue-600">{stock.symbol}</td>
              <td className="px-4 py-3 text-gray-700 max-w-[160px] truncate">{stock.name || '—'}</td>
              <td className="px-4 py-3 font-medium">{formatPrice(stock.price)}</td>
              <td className={`px-4 py-3 font-medium ${(stock.change_pct ?? 0) >= 0 ? 'text-green-600' : 'text-red-500'}`}>
                {stock.change_pct != null ? `${stock.change_pct >= 0 ? '+' : ''}${stock.change_pct.toFixed(2)}%` : '—'}
              </td>
              <td className="px-4 py-3 text-gray-600">{formatMarketCap(stock.market_cap)}</td>
              <td className="px-4 py-3 text-gray-600">{formatPE(stock.pe_ratio)}</td>
              <td className={`px-4 py-3 font-semibold ${rsiColor(stock.rsi_14)}`}>
                {stock.rsi_14?.toFixed(1) ?? '—'}
              </td>
              <td className="px-4 py-3 text-gray-500 text-xs">{stock.sector || '—'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
