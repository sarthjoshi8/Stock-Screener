// hooks/useLivePrice.js — WebSocket live price subscription
// Author: Sarth Hemant Joshi | github.com/SarthJoshi

import { useEffect, useRef, useCallback } from 'react';
import { useDispatch } from 'react-redux';
import { updateLivePrice } from '../store/stocksSlice';

const WS_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8000/ws/prices';

/**
 * Custom hook that opens a persistent WebSocket connection
 * and subscribes/unsubscribes to live price updates per symbol.
 *
 * Usage:
 *   const { subscribe, unsubscribe } = useLivePrice();
 *   subscribe('AAPL');
 */
export const useLivePrice = () => {
  const dispatch    = useDispatch();
  const wsRef       = useRef(null);
  const reconnectRef= useRef(null);
  const subscribedRef = useRef(new Set());

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      console.log('[WS] Connected to price feed');
      // Re-subscribe to all symbols after reconnect
      subscribedRef.current.forEach(sym => {
        ws.send(JSON.stringify({ action: 'subscribe', symbol: sym }));
      });
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.symbol && data.price != null) {
          dispatch(updateLivePrice(data));
        }
      } catch { /* ignore malformed messages */ }
    };

    ws.onclose = () => {
      console.log('[WS] Disconnected — reconnecting in 3s');
      reconnectRef.current = setTimeout(connect, 3000);
    };

    ws.onerror = (err) => {
      console.error('[WS] Error:', err);
      ws.close();
    };
  }, [dispatch]);

  useEffect(() => {
    connect();
    return () => {
      clearTimeout(reconnectRef.current);
      wsRef.current?.close();
    };
  }, [connect]);

  const subscribe = useCallback((symbol) => {
    const sym = symbol.toUpperCase();
    subscribedRef.current.add(sym);
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ action: 'subscribe', symbol: sym }));
    }
  }, []);

  const unsubscribe = useCallback((symbol) => {
    const sym = symbol.toUpperCase();
    subscribedRef.current.delete(sym);
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ action: 'unsubscribe', symbol: sym }));
    }
  }, []);

  return { subscribe, unsubscribe };
};
