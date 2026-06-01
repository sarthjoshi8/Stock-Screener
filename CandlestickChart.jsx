// components/CandlestickChart.jsx — OHLCV chart using Recharts
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import {
  ComposedChart, Bar, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer,
} from 'recharts';

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  const d = payload[0]?.payload;
  return (
    <div className="bg-white border border-gray-200 rounded-lg shadow-lg p-3 text-xs">
      <p className="font-semibold text-gray-700 mb-1">{label}</p>
      <p>Open:  <span className="font-medium">${d?.open?.toFixed(2)}</span></p>
      <p>High:  <span className="font-medium text-green-600">${d?.high?.toFixed(2)}</span></p>
      <p>Low:   <span className="font-medium text-red-500">${d?.low?.toFixed(2)}</span></p>
      <p>Close: <span className="font-medium">${d?.close?.toFixed(2)}</span></p>
      <p className="mt-1 text-gray-400">
        Vol: {(d?.volume / 1e6)?.toFixed(2)}M
      </p>
    </div>
  );
};

export default function CandlestickChart({ data = [], symbol }) {
  if (!data || data.length === 0) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-400 text-sm">
        No price history available
      </div>
    );
  }

  // Sample to last 90 data points for performance
  const chartData = data.slice(-90).map(d => ({
    ...d,
    date: new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
    // Bar chart trick: [low, high] for the "wick", open/close for body
    priceRange: [d.low, d.high],
    isGreen: d.close >= d.open,
  }));

  return (
    <div className="w-full">
      <h3 className="text-sm font-semibold text-gray-600 mb-3">{symbol} — Price History (90 days)</h3>
      <ResponsiveContainer width="100%" height={300}>
        <ComposedChart data={chartData} margin={{ top: 5, right: 20, left: 10, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
          <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#9ca3af' }} interval={14} />
          <YAxis domain={['auto', 'auto']} tick={{ fontSize: 10, fill: '#9ca3af' }}
                 tickFormatter={v => `$${v}`} width={55} />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ fontSize: '11px' }} />
          <Line type="monotone" dataKey="close" stroke="#3b82f6" dot={false}
                strokeWidth={1.5} name="Close" />
          <Line type="monotone" dataKey="sma20" stroke="#f59e0b" dot={false}
                strokeWidth={1} strokeDasharray="4 2" name="SMA 20" />
          <Bar dataKey="volume" fill="#e5e7eb" opacity={0.4} name="Volume"
               yAxisId={1} />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
