// components/LiveTicker.jsx — Scrolling live price ticker bar
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { fetchQuote } from '../store/stocksSlice';
import { useLivePrice } from '../hooks/useLivePrice';

const TICKER_SYMBOLS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA', 'META', 'JPM', 'NFLX', 'AMD'];

export default function LiveTicker() {
  const dispatch = useDispatch();
  const { subscribe } = useLivePrice();
  const quotes = useSelector(state => state.stocks.quotes);

  useEffect(() => {
    TICKER_SYMBOLS.forEach(sym => {
      dispatch(fetchQuote(sym));
      subscribe(sym);
    });
  }, [dispatch, subscribe]);

  return (
    <div className="bg-gray-900 text-white py-2 overflow-hidden">
      <div className="flex animate-marquee gap-12 whitespace-nowrap">
        {[...TICKER_SYMBOLS, ...TICKER_SYMBOLS].map((sym, i) => {
          const q = quotes[sym];
          const up = (q?.change ?? 0) >= 0;
          return (
            <span key={`${sym}-${i}`} className="flex items-center gap-2 text-sm">
              <span className="font-bold">{sym}</span>
              <span className="text-gray-300">{q?.price != null ? `$${q.price.toFixed(2)}` : '…'}</span>
              {q?.change != null && (
                <span className={up ? 'text-green-400' : 'text-red-400'}>
                  {up ? '▲' : '▼'} {Math.abs(q.change_pct).toFixed(2)}%
                </span>
              )}
            </span>
          );
        })}
      </div>
    </div>
  );
}
