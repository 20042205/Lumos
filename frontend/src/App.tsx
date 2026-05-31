import { AnimatePresence, motion } from 'motion/react'
import { Sidebar } from './components/shared/Sidebar'
import { HomeDashboard } from './screens/HomeDashboard'
import { KnowledgeGalaxy } from './screens/KnowledgeGalaxy'
import { SearchConversation } from './screens/SearchConversation'
import { CreatorMode } from './screens/CreatorMode'
import { FocusShield } from './screens/FocusShield'
import { FileLibrary } from './screens/FileLibrary'
import { Settings } from './screens/Settings'
import { RightsCharter } from './screens/RightsCharter'
import { useUIStore } from './store/uiStore'
import { useWebSocket } from './hooks/useWebSocket'
import { useFileIndex } from './hooks/useFileIndex'

function ScreenContent() {
  const activeScreen = useUIStore(s => s.activeScreen)

  const screens: Record<string, React.ReactNode> = {
    home:     <HomeDashboard />,
    galaxy:   <KnowledgeGalaxy />,
    search:   <SearchConversation />,
    creator:  <CreatorMode />,
    focus:    <FocusShield />,
    files:    <FileLibrary />,
    settings: <Settings />,
    rights:   <RightsCharter />,
    about:    <Settings />,
  }

  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={activeScreen}
        initial={{ opacity: 0, y: 6 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -4 }}
        transition={{ duration: 0.25, ease: 'easeOut' }}
        style={{ flex: 1, height: '100%', overflow: 'hidden', position: 'relative' }}
      >
        {screens[activeScreen] ?? screens.home}
      </motion.div>
    </AnimatePresence>
  )
}

export default function App() {
  useWebSocket()
  useFileIndex()

  const activeScreen = useUIStore(s => s.activeScreen)
  const isFullScreen = activeScreen === 'galaxy'

  return (
    <div
      style={{
        display: 'flex', width: '100vw', height: '100vh',
        background: 'var(--bg-base)', overflow: 'hidden',
      }}
    >
      <AnimatePresence>
        {!isFullScreen && (
          <motion.div
            key="sidebar"
            initial={{ x: -240, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: -240, opacity: 0 }}
            transition={{ duration: 0.3, ease: 'easeOut' }}
            style={{ height: '100%', flexShrink: 0 }}
          >
            <Sidebar />
          </motion.div>
        )}
      </AnimatePresence>

      <ScreenContent />
    </div>
  )
}
