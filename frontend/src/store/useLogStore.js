/**
 * 日志状态管理 Store (Zustand)
 */
import { create } from 'zustand';

const useLogStore = create((set, get) => ({
  // 状态
  logs: [],
  filteredLogs: [],
  selectedLog: null,
  filters: {
    level: 'all',
    search: '',
    startDate: null,
    endDate: null
  },
  isLoading: false,
  error: null,

  // 操作
  setLogs: (logs) => set({ logs, filteredLogs: logs }),

  addLog: (log) => set((state) => {
    const newLogs = [...state.logs, log];
    return {
      logs: newLogs,
      filteredLogs: get().applyFilters(newLogs, state.filters)
    };
  }),

  addLogs: (newLogs) => set((state) => {
    const logs = [...state.logs, ...newLogs];
    return {
      logs,
      filteredLogs: get().applyFilters(logs, state.filters)
    };
  }),

  setSelectedLog: (log) => set({ selectedLog: log }),

  setFilter: (filterType, value) => set((state) => {
    const newFilters = { ...state.filters, [filterType]: value };
    return {
      filters: newFilters,
      filteredLogs: get().applyFilters(state.logs, newFilters)
    };
  }),

  clearLogs: () => set({
    logs: [],
    filteredLogs: [],
    selectedLog: null
  }),

  setLoading: (loading) => set({ isLoading: loading }),

  setError: (error) => set({ error }),

  clearError: () => set({ error: null }),

  // 过滤逻辑
  applyFilters: (logs, filters) => {
    let filtered = [...logs];

    // 按级别过滤
    if (filters.level !== 'all') {
      filtered = filtered.filter(log => log.level === filters.level);
    }

    // 按搜索词过滤
    if (filters.search) {
      const searchLower = filters.search.toLowerCase();
      filtered = filtered.filter(log =>
        log.message.toLowerCase().includes(searchLower) ||
        (log.agent_name && log.agent_name.toLowerCase().includes(searchLower))
      );
    }

    // 按日期范围过滤
    if (filters.startDate) {
      filtered = filtered.filter(log => log.timestamp >= filters.startDate);
    }

    if (filters.endDate) {
      filtered = filtered.filter(log => log.timestamp <= filters.endDate);
    }

    return filtered;
  },

  // 统计信息
  getLogStats: () => {
    const { logs } = get();
    const stats = {
      total: logs.length,
      info: 0,
      warning: 0,
      error: 0,
      success: 0,
      debug: 0
    };

    logs.forEach(log => {
      if (stats[log.level] !== undefined) {
        stats[log.level]++;
      }
    });

    return stats;
  },

  // 重置
  reset: () => set({
    logs: [],
    filteredLogs: [],
    selectedLog: null,
    filters: {
      level: 'all',
      search: '',
      startDate: null,
      endDate: null
    },
    isLoading: false,
    error: null
  })
}));

export default useLogStore;
