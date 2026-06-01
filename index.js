// store/index.js — Redux store configuration
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { configureStore } from '@reduxjs/toolkit';
import stocksReducer    from './stocksSlice';
import portfolioReducer from './portfolioSlice';

export const store = configureStore({
  reducer: {
    stocks:    stocksReducer,
    portfolio: portfolioReducer,
  },
});
