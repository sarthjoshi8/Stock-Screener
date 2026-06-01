// components/PortfolioSummary.jsx — Portfolio P&L summary card
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { useSelector } from 'react-redux';
import { formatPrice, pnlColor, pnlPrefix } from '../utils/formatters';

export default function PortfolioSummary() {
  const { summary, holdings } = useSelector(state => state.portfolio);

  if (!summary) {
    return <div className="text-gray-400 text-sm text-center py-8">Loading portfolio...</div>;
  }

  const cards = [
    { label: 'Total Invested', value: formatPrice(summary.total_invested), sub: null },
    { label: 'Current Value',  value: formatPrice(summary.total_current),  sub: null },
    {
      label: 'Total P&L',
      value: `${pnlPrefix(summary.total_pnl)}${formatPrice(summary.total_pnl)}`,
      sub:   `${pnlPrefix(summary.total_pnl_pct)}${summary.total_pnl_pct?.toFixed(2)}%`,
      color: pnlColor(summary.total_pnl),
    },
    { label: 'Holdings', value: holdings.length, sub: 'positions' },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
      {cards.map(({ label, value, sub, color }) => (
        <div key={label} className="bg-white rounded-xl border border-gray-100 shadow-sm p-4">
          <p className="text-xs text-gray-400 uppercase tracking-wide">{label}</p>
          <p className={`text-xl font-bold mt-1 ${color || 'text-gray-800'}`}>{value}</p>
          {sub && <p className={`text-xs mt-0.5 ${color || 'text-gray-400'}`}>{sub}</p>}
        </div>
      ))}
    </div>
  );
}
