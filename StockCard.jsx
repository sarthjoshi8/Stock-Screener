// components/StockCard.jsx — Quote card with live price
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { useEffect } from 'react';
import { useSelector } from 'react-redux';
import { useLivePrice } from '../hooks/useLivePrice';
import { formatPrice, formatChange, formatVolume } from '../utils/formatters';

export default function StockCard({ symbol }) {
  const { subscribe, unsubscribe } = useLivePrice();
  const quote = useSelector(state => state.stocks.quotes[symbol]);

  useEffect(() => {
    subscribe(symbol);
    return () => unsubscribe(symbol);
  }, [symbol, subscribe, unsubscribe]);

  if (!quote) {
    return (
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-4 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-20 mb-2" />
        <div className="h-8 bg-gray-200 rounded w-32" />
      </div>
    );
  }

  const { text: changeText, color: changeColor } = formatChange(quote.change, quote.change_pct);

  return (
    <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-4 hover:shadow-md transition-shadow">
      <div className="flex justify-between items-start mb-1">
        <span className="font-bold text-gray-900 text-lg">{quote.symbol}</span>
        <span className={`text-sm font-medium ${changeColor}`}>{changeText}</span>
      </div>
      <p className="text-2xl font-bold text-gray-800">{formatPrice(quote.price)}</p>
      {quote.indicators && (
        <div className="mt-3 flex gap-3 text-xs text-gray-400">
          <span>RSI {quote.indicators.rsi_14?.toFixed(1) ?? '—'}</span>
          <span>Vol {formatVolume(quote.volume)}</span>
          {quote.indicators.above_sma_200 != null && (
            <span className={quote.indicators.above_sma_200 ? 'text-green-500' : 'text-red-400'}>
              {quote.indicators.above_sma_200 ? '↑ 200MA' : '↓ 200MA'}
            </span>
          )}
        </div>
      )}
    </div>
  );
}
