import { create } from 'zustand'
import { ringCount } from '../lib/utils'

interface WSState {
  connected: boolean
  clickCounts: Record<string, number>
  ringCounts: Record<string, number>
  setConnected: (v: boolean) => void
  initCounts: (clicks: Record<string, number>) => void
  updateCount: (path: string, count: number, rings: number) => void
}

export const useWsStore = create<WSState>((set) => ({
  connected: false,
  clickCounts: {},
  ringCounts: {},

  setConnected: (v) => set({ connected: v }),

  initCounts: (clicks) => {
    const ringCounts: Record<string, number> = {}
    for (const [path, count] of Object.entries(clicks)) {
      ringCounts[path] = ringCount(count)
    }
    set({ clickCounts: clicks, ringCounts })
  },

  updateCount: (path, count, rings) =>
    set((s) => ({
      clickCounts: { ...s.clickCounts, [path]: count },
      ringCounts: { ...s.ringCounts, [path]: rings },
    })),
}))
