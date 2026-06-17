import { create } from "zustand";
import type { Source, Job, ActiveTab, JobWithSource } from "./types";

interface AppState {
  sources: Source[];
  activeJob: Job | null;
  activeTab: ActiveTab;
  isLoadingSources: boolean;

  jobs: JobWithSource[];
  isLoadingJobs: boolean;

  setSources: (sources: Source[]) => void;
  addSource: (source: Source) => void;
  removeSource: (id: string) => void;
  setActiveJob: (job: Job | null) => void;
  setActiveTab: (tab: ActiveTab) => void;
  setIsLoadingSources: (isLoading: boolean) => void;
  setJobs: (jobs: JobWithSource[]) => void;
  setIsLoadingJobs: (isLoading: boolean) => void;
}

export const useAppStore = create<AppState>((set) => ({
  sources: [],
  activeJob: null,
  activeTab: "sources",
  isLoadingSources: true,

  jobs: [],
  isLoadingJobs: true,

  setSources: (sources) => set({ sources, isLoadingSources: false }),
  addSource: (source) =>
    set((state) => ({ sources: [...state.sources, source] })),
  removeSource: (id) =>
    set((state) => ({
      sources: state.sources.filter((s) => s.id !== id),
    })),
  setActiveJob: (job) => set({ activeJob: job }),
  setActiveTab: (tab) => set({ activeTab: tab }),
  setIsLoadingSources: (isLoading) => set({ isLoadingSources: isLoading }),
  setJobs: (jobs) => set({ jobs, isLoadingJobs: false }),
  setIsLoadingJobs: (isLoading) => set({ isLoadingJobs: isLoading }),
}));