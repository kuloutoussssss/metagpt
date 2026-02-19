/**
 * 项目状态管理 Store (Zustand)
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

const useProjectStore = create(
  persist(
    (set, get) => ({
      // 状态
      projects: [],
      currentProject: null,
      isLoading: false,
      error: null,

      // 操作
      setProjects: (projects) => set({ projects }),
      
      setCurrentProject: (project) => set({ currentProject: project }),
      
      addProject: (project) => set((state) => ({
        projects: [...state.projects, project]
      })),
      
      updateProject: (projectId, updates) => set((state) => ({
        projects: state.projects.map(p =>
          p.id === projectId ? { ...p, ...updates } : p
        ),
        currentProject: state.currentProject?.id === projectId
          ? { ...state.currentProject, ...updates }
          : state.currentProject
      })),
      
      removeProject: (projectId) => set((state) => ({
        projects: state.projects.filter(p => p.id !== projectId),
        currentProject: state.currentProject?.id === projectId
          ? null
          : state.currentProject
      })),
      
      setLoading: (loading) => set({ isLoading: loading }),
      
      setError: (error) => set({ error }),

      // 计算属性
      getProjectById: (projectId) => {
        const { projects } = get();
        return projects.find(p => p.id === projectId);
      },

      getProjectsByStatus: (status) => {
        const { projects } = get();
        return projects.filter(p => p.status === status);
      },

      getActiveProjects: () => {
        const { projects } = get();
        return projects.filter(p => ['active', 'processing', 'queued'].includes(p.status));
      },

      // 工具方法
      clearError: () => set({ error: null }),
      
      reset: () => set({
        projects: [],
        currentProject: null,
        isLoading: false,
        error: null
      })
    }),
    {
      name: 'project-storage', // localStorage key
      partialize: (state) => ({
        projects: state.projects,
        currentProject: state.currentProject
      })
    }
  )
);

export default useProjectStore;
