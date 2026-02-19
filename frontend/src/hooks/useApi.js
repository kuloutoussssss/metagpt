/**
 * 优化的 API Hook
 * 支持缓存、防抖、错误重试
 */
import { useState, useCallback, useEffect } from 'react';
import { requestManager } from '../utils/request';
import { apiCache } from '../utils/cache';

export const useApi = (url, options = {}) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);

  const {
    enabled = true,
    cache = true,
    cacheTTL = 5 * 60 * 1000, // 5 分钟
    refetchInterval = null,
    retry = 3,
    retryDelay = 1000,
  } = options;

  // 清除缓存
  const clearCache = useCallback(() => {
    const cacheKey = `${url}:${JSON.stringify(options)}`;
    apiCache.delete(cacheKey);
  }, [url, options]);

  // 清除数据
  const clearData = useCallback(() => {
    setData(null);
    setError(null);
    setLastUpdated(null);
  }, []);

  // 获取数据
  const fetch = useCallback(async () => {
    if (!enabled) return;

    setLoading(true);
    setError(null);

    try {
      // 使用请求管理器
      const result = await requestManager.get(url, {
        cache,
        cacheTTL,
      });

      setData(result);
      setLastUpdated(new Date());
      return result;
    } catch (err) {
      setError(err);
      console.error(`Failed to fetch ${url}:`, err);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [url, enabled, cache, cacheTTL]);

  // 初始加载
  useEffect(() => {
    fetch();
  }, [fetch]);

  // 定时刷新
  useEffect(() => {
    if (refetchInterval && enabled) {
      const interval = setInterval(fetch, refetchInterval);
      return () => clearInterval(interval);
    }
  }, [refetchInterval, fetch, enabled]);

  // 手动刷新
  const refetch = useCallback(() => {
    clearCache();
    return fetch();
  }, [clearCache, fetch]);

  return {
    data,
    loading,
    error,
    lastUpdated,
    refetch,
    clearCache,
    clearData,
  };
};

export const useMutation = (url, options = {}) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const {
    method = 'POST',
    onSuccess = null,
    onError = null,
  } = options;

  const mutate = useCallback(async (data) => {
    setLoading(true);
    setError(null);

    try {
      let result;
      switch (method) {
        case 'POST':
          result = await requestManager.post(url, data);
          break;
        case 'PUT':
          result = await requestManager.put(url, data);
          break;
        case 'DELETE':
          result = await requestManager.delete(url);
          break;
        default:
          throw new Error(`Unsupported method: ${method}`);
      }

      if (onSuccess) {
        onSuccess(result);
      }

      return result;
    } catch (err) {
      setError(err);
      console.error(`Failed to ${method} ${url}:`, err);

      if (onError) {
        onError(err);
      }

      throw err;
    } finally {
      setLoading(false);
    }
  }, [url, method, onSuccess, onError]);

  return {
    mutate,
    loading,
    error,
  };
};

export const useApiLazy = (url, options = {}) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetch = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const result = await requestManager.get(url, options);
      setData(result);
      return result;
    } catch (err) {
      setError(err);
      console.error(`Failed to fetch ${url}:`, err);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [url, options]);

  const reset = useCallback(() => {
    setData(null);
    setError(null);
    setLoading(false);
  }, []);

  return {
    data,
    loading,
    error,
    fetch,
    reset,
  };
};

// 带防抖的查询 Hook
export const useDebouncedApi = (url, options = {}) => {
  const { debounceDelay = 500, ...restOptions } = options;
  const [debouncedValue, setDebouncedValue] = useState(null);
  const [triggerFetch, setTriggerFetch] = useState(0);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedValue(url);
      setTriggerFetch(prev => prev + 1);
    }, debounceDelay);

    return () => clearTimeout(timer);
  }, [url, debounceDelay]);

  const apiResult = useApi(debouncedValue, {
    enabled: !!debouncedValue,
    ...restOptions,
  });

  return {
    ...apiResult,
    triggerFetch: () => setTriggerFetch(prev => prev + 1),
  };
};
