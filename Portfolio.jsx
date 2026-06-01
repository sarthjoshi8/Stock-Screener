// pages/Portfolio.jsx — Portfolio tracker page
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchPortfolio, addHolding, deleteHolding } from '../store/portfolioSlice';
import PortfolioSummary from '../components/PortfolioSummary';
import { formatPrice, pnlColor, pnlPrefix } from '../utils/formatters';

export default function Portfolio() {
  const dispatch  = useDispatch();
  const { holdings, loading, error } = useSelector(state => state.portfolio);
  const [form, setForm] = useState({ symbol: '', qty: '', buy_price: '' });
  const [formErr, setFormErr] = useState('');

  useEffect(() => { dispatch(fetchPortfolio()); }, [dispatch]);

  const handleAdd = async (e) => {
    e.preventDefault();
    setFormErr('');
    if (!form.symbol || !form.qty || !form.buy_price) {
      setFormErr('All fields are required');
      return;
    }
    const result = await dispatch(addHolding({
      symbol:    form.symbol.toUpperCase(),
      qty:       parseFloat(form.qty),
      buy_price: parseFloat(form.buy_price),
    }));
    if (addHolding.fulfilled.match(result)) {
      setForm({ symbol: '', qty: '', buy_price: '' });
      dispatch(fetchPortfolio());
    }
  };

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">💼 Portfolio Tracker</h1>

      <PortfolioSummary />

      {/* Add holding form */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 mb-6">
        <h2 className="text-sm font-semibold text-gray-600 uppercase tracking-wide mb-4">Add Holding</h2>
        <form onSubmit={handleAdd} className="flex flex-wrap gap-3 items-end">
          {[
            { key: 'symbol',    label: 'Symbol',     placeholder: 'AAPL',  type: 'text'   },
            { key: 'qty',       label: 'Qty (shares)',placeholder: '10',    type: 'number' },
            { key: 'buy_price', label: 'Buy Price ($)',placeholder: '150.00',type: 'number' },
          ].map(({ key, label, placeholder, type }) => (
            <div key={key} className="flex-1 min-w-[140px]">
              <label className="block text-xs text-gray-500 mb-1">{label}</label>
              <input type={type} value={form[key]} placeholder={placeholder}
                     onChange={e => setForm(f => ({ ...f, [key]: e.target.value }))}
                     className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm
                                focus:outline-none focus:ring-2 focus:ring-blue-500" />
            </div>
          ))}
          <button type="submit"
                  className="px-5 py-2 bg-blue-600 text-white font-semibold rounded-lg
                             hover:bg-blue-700 transition whitespace-nowrap">
            + Add
          </button>
        </form>
        {formErr && <p className="text-red-500 text-xs mt-2">{formErr}</p>}
      </div>

      {/* Holdings table */}
      {loading ? (
        <p className="text-gray-400 text-sm text-center py-8">Loading portfolio...</p>
      ) : error ? (
        <p className="text-red-500 text-sm">{error}</p>
      ) : (
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                {['Symbol', 'Qty', 'Buy Price', 'Current', 'Cost', 'Current Value', 'P&L', 'P&L %', ''].map(h => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {holdings.map(h => (
                <tr key={h.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3 font-bold text-blue-600">{h.symbol}</td>
                  <td className="px-4 py-3 text-gray-700">{h.qty}</td>
                  <td className="px-4 py-3 text-gray-600">{formatPrice(h.buy_price)}</td>
                  <td className="px-4 py-3 font-medium">{formatPrice(h.current_price)}</td>
                  <td className="px-4 py-3 text-gray-500">{formatPrice(h.buy_price * h.qty)}</td>
                  <td className="px-4 py-3 font-medium">{formatPrice(h.current_value)}</td>
                  <td className={`px-4 py-3 font-semibold ${pnlColor(h.pnl)}`}>
                    {h.pnl != null ? `${pnlPrefix(h.pnl)}${formatPrice(h.pnl)}` : '—'}
                  </td>
                  <td className={`px-4 py-3 font-semibold ${pnlColor(h.pnl_pct)}`}>
                    {h.pnl_pct != null ? `${pnlPrefix(h.pnl_pct)}${h.pnl_pct.toFixed(2)}%` : '—'}
                  </td>
                  <td className="px-4 py-3">
                    <button onClick={() => dispatch(deleteHolding(h.id))}
                            className="text-xs text-red-400 hover:text-red-600 transition">
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
              {holdings.length === 0 && (
                <tr>
                  <td colSpan={9} className="px-4 py-12 text-center text-gray-400">
                    No holdings yet. Add your first position above.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
