import { create } from 'zustand'
import type { FileEntry } from '../types/api'

export interface KBStats {
  file_count: number
  cluster_count: number
  graph_count: number
}

interface FilesState {
  files: FileEntry[]
  graphFiles: string[]
  stats: KBStats | null
  loading: boolean
  error: string | null
  setFiles: (files: FileEntry[]) => void
  setGraphFiles: (graphs: string[]) => void
  setStats: (stats: KBStats) => void
  setLoading: (v: boolean) => void
  setError: (e: string | null) => void
}

export const useFilesStore = create<FilesState>((set) => ({
  files: [],
  graphFiles: [],
  stats: null,
  loading: false,
  error: null,
  setFiles: (files) => set({ files }),
  setGraphFiles: (graphFiles) => set({ graphFiles }),
  setStats: (stats) => set({ stats }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
}))
