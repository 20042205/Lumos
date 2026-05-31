import { create } from 'zustand'
import type { ScreenId } from '../types/ui'

interface UIState {
  activeScreen: ScreenId
  focusTimerActive: boolean
  focusTimerSeconds: number
  focusPhase: 'idle' | 'running' | 'break'
  navigate: (screen: ScreenId) => void
  setFocusTimerActive: (v: boolean) => void
  setFocusTimerSeconds: (s: number) => void
  setFocusPhase: (p: 'idle' | 'running' | 'break') => void
}

export const useUIStore = create<UIState>((set) => ({
  activeScreen: 'home',
  focusTimerActive: false,
  focusTimerSeconds: 0,
  focusPhase: 'idle',
  navigate: (screen) => set({ activeScreen: screen }),
  setFocusTimerActive: (v) => set({ focusTimerActive: v }),
  setFocusTimerSeconds: (s) => set({ focusTimerSeconds: s }),
  setFocusPhase: (p) => set({ focusPhase: p }),
}))
