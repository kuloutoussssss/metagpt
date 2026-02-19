/**
 * 配置状态管理 Store (Zustand)
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

const useConfigStore = create(
  persist(
    (set, get) => ({
      // 状态
      config: {
        provider: 'openai',
        apiKey: '',
        apiBase: 'https://api.openai.com/v1',
        model: 'gpt-3.5-turbo',
        temperature: 0.7,
        maxTokens: 2000
      },
      recentProviders: [],
      isLoading: false,
      error: null,

      // 操作
      setConfig: (config) => set({ config: { ...get().config, ...config } }),

      updateConfig: (updates) => set((state) => ({
        config: { ...state.config, ...updates }
      })),

      addToRecentProviders: (provider) => set((state) => {
        const filtered = state.recentProviders.filter(p => p !== provider);
        return {
          recentProviders: [provider, ...filtered].slice(0, 5)
        };
      }),

      setLoading: (loading) => set({ isLoading: loading }),

      setError: (error) => set({ error }),

      clearError: () => set({ error: null }),

      // 工具方法
      reset: () => set({
        config: {
          provider: 'openai',
          apiKey: '',
          apiBase: 'https://api.openai.com/v1',
          model: 'gpt-3.5-turbo',
          temperature: 0.7,
          maxTokens: 2000
        },
        recentProviders: [],
        isLoading: false,
        error: null
      })
    }),
    {
      name: 'config-storage',
      partialize: (state) => ({
        config: state.config,
        recentProviders: state.recentProviders
      })
    }
  )
);

export default useConfigStore;
