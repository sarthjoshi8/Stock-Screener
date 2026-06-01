// pages/Dashboard.jsx — Main market dashboard
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchQuote, fetchHistory, setActiveSymbol } from '../store/stocksSlice';
import StockCard        from '../components/StockCard';
import CandlestickChart from '../components/CandlestickChart';

const WATCHLIST = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA'];

export default function Dashboard() {
  const dispatch     = useDispatch();
  const activeSymbol = useSelector(state => state.stocks.activeSymbol);
  const history      = useSelector(state => state.stocks.history[activeSymbol]);
  const [period, setPeriod] = useState('3mo');

  useEffect(() => {
    WATCHLIST.forEach(sym => dispatch(fetchQuote(sym)));
  }, [dispatch]);

  useEffect(() => {
    dispatch(fetchHistory({ symbol: activeSymbol, period }));
  }, [dispatch, activeSymbol, period]);

  const handleSelectSymbol = (sym) => dispatch(setActiveSymbol(sym));

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">📊 Market Dashboard</h1>

      {/* Watchlist cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 mb-8">
        {WATCHLIST.map(sym => (
          <div key={sym} onClick={() => handleSelectSymbol(sym)}
               className={`cursor-pointer rounded-xl transition-all
                          ${activeSymbol === sym ? 'ring-2 ring-blue-500 ring-offset-1' : ''}`}>
            <StockCard symbol={sym} />
          </div>
        ))}
      </div>

      {/* Chart panel */}
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-gray-800">{activeSymbol}</h2>
          <div className="flex gap-1">
            {['1mo', '3mo', '6mo', '1y', '2y'].map(p => (
              <button key={p} onClick={() => setPeriod(p)}
                      className={`px-3 py-1 text-xs rounded-lg font-medium transition
                                 ${period === p ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'}`}>
                {p}
              </button>
            ))}
          </div>
        </div>
        <CandlestickChart data={history} symbol={activeSymbol} />
      </div>
    </div>
  );
}
