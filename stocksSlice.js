// store/stocksSlice.js — Redux slice for stock data
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

const API = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const fetchQuote = createAsyncThunk('stocks/fetchQuote', async (symbol, { rejectWithValue }) => {
  try {
    const res  = await fetch(`${API}/api/stocks/${symbol}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Failed to fetch quote');
    return data;
  } catch (err) { return rejectWithValue(err.message); }
});

export const fetchHistory = createAsyncThunk('stocks/fetchHistory', async ({ symbol, period = '1y' }, { rejectWithValue }) => {
  try {
    const res  = await fetch(`${API}/api/stocks/${symbol}/history?period=${period}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Failed to fetch history');
    return { symbol, data };
  } catch (err) { return rejectWithValue(err.message); }
});

export const searchStocks = createAsyncThunk('stocks/search', async (query, { rejectWithValue }) => {
  try {
    const res  = await fetch(`${API}/api/stocks/search?q=${encodeURIComponent(query)}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Search failed');
    return data;
  } catch (err) { return rejectWithValue(err.message); }
});

const stocksSlice = createSlice({
  name: 'stocks',
  initialState: {
    quotes:       {},   // symbol → quote data
    history:      {},   // symbol → OHLCV array
    searchResults:[],
    loading:      false,
    error:        null,
    activeSymbol: 'AAPL',
  },
  reducers: {
    setActiveSymbol: (state, action) => { state.activeSymbol = action.payload.toUpperCase(); },
    updateLivePrice: (state, action) => {
      const { symbol, price, change, change_pct } = action.payload;
      if (state.quotes[symbol]) {
        state.quotes[symbol].price      = price;
        state.quotes[symbol].change     = change;
        state.quotes[symbol].change_pct = change_pct;
      }
    },
    clearSearch: (state) => { state.searchResults = []; },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchQuote.pending,   (state)          => { state.loading = true; state.error = null; })
      .addCase(fetchQuote.fulfilled, (state, action)  => {
        state.loading = false;
        state.quotes[action.payload.symbol] = action.payload;
      })
      .addCase(fetchQuote.rejected,  (state, action)  => { state.loading = false; state.error = action.payload; })
      .addCase(fetchHistory.fulfilled,(state, action) => {
        state.history[action.payload.symbol] = action.payload.data;
      })
      .addCase(searchStocks.fulfilled,(state, action) => { state.searchResults = action.payload; });
  },
});

export const { setActiveSymbol, updateLivePrice, clearSearch } = stocksSlice.actions;
export default stocksSlice.reducer;
