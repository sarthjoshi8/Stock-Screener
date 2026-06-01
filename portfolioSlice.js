// store/portfolioSlice.js — Redux slice for portfolio management
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

const API = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const fetchPortfolio = createAsyncThunk('portfolio/fetch', async (_, { rejectWithValue }) => {
  try {
    const res  = await fetch(`${API}/api/portfolio/`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Failed to fetch portfolio');
    return data;
  } catch (err) { return rejectWithValue(err.message); }
});

export const addHolding = createAsyncThunk('portfolio/add', async (holding, { rejectWithValue }) => {
  try {
    const res = await fetch(`${API}/api/portfolio/add`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify(holding),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Failed to add holding');
    return data;
  } catch (err) { return rejectWithValue(err.message); }
});

export const deleteHolding = createAsyncThunk('portfolio/delete', async (id, { rejectWithValue }) => {
  try {
    const res = await fetch(`${API}/api/portfolio/${id}`, { method: 'DELETE' });
    if (!res.ok) throw new Error('Failed to delete');
    return id;
  } catch (err) { return rejectWithValue(err.message); }
});

const portfolioSlice = createSlice({
  name: 'portfolio',
  initialState: {
    holdings: [],
    summary:  null,
    loading:  false,
    error:    null,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchPortfolio.pending,   (state)          => { state.loading = true; })
      .addCase(fetchPortfolio.fulfilled, (state, action)  => {
        state.loading  = false;
        state.holdings = action.payload.holdings;
        state.summary  = action.payload.summary;
      })
      .addCase(fetchPortfolio.rejected,  (state, action)  => { state.loading = false; state.error = action.payload; })
      .addCase(addHolding.fulfilled,     (state, action)  => { state.holdings.unshift(action.payload); })
      .addCase(deleteHolding.fulfilled,  (state, action)  => {
        state.holdings = state.holdings.filter(h => h.id !== action.payload);
      });
  },
});

export default portfolioSlice.reducer;
