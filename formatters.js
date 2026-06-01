// utils/formatters.js — Display formatting helpers
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

export const formatPrice = (price) => {
  if (price == null) return '—';
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: 2 }).format(price);
};

export const formatChange = (change, pct) => {
  if (change == null) return '—';
  const sign   = change >= 0 ? '+' : '';
  const color  = change >= 0 ? 'text-green-500' : 'text-red-500';
  const arrow  = change >= 0 ? '▲' : '▼';
  return { text: `${arrow} ${sign}${change.toFixed(2)} (${sign}${pct?.toFixed(2)}%)`, color };
};

export const formatMarketCap = (cap) => {
  if (cap == null) return '—';
  if (cap >= 1e12) return `$${(cap / 1e12).toFixed(2)}T`;
  if (cap >= 1e9)  return `$${(cap / 1e9).toFixed(2)}B`;
  if (cap >= 1e6)  return `$${(cap / 1e6).toFixed(2)}M`;
  return `$${cap}`;
};

export const formatVolume = (vol) => {
  if (vol == null) return '—';
  if (vol >= 1e9) return `${(vol / 1e9).toFixed(2)}B`;
  if (vol >= 1e6) return `${(vol / 1e6).toFixed(2)}M`;
  if (vol >= 1e3) return `${(vol / 1e3).toFixed(1)}K`;
  return vol.toString();
};

export const formatPE = (pe) => (pe == null ? '—' : pe.toFixed(2));

export const rsiColor = (rsi) => {
  if (rsi == null)  return 'text-gray-400';
  if (rsi < 30)     return 'text-blue-500';   // oversold
  if (rsi > 70)     return 'text-red-500';    // overbought
  return 'text-gray-700';                     // neutral
};

export const pnlColor  = (pnl)    => pnl >= 0 ? 'text-green-600' : 'text-red-500';
export const pnlPrefix = (pnl)    => pnl >= 0 ? '+' : '';
