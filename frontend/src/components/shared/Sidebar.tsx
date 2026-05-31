import { motion, AnimatePresence } from 'motion/react'
import {
  Home, Network, Search, Sparkles, FolderOpen,
  Shield, Settings, Zap,
  CircleDot, ScrollText, Target, FileBox, Lightbulb, Info,
} from 'lucide-react'
import { useUIStore } from '../../store/uiStore'
import { useWsStore } from '../../store/wsStore'
import { useFilesStore } from '../../store/filesStore'
import type { ScreenId } from '../../types/ui'
import { SETTINGS_FAMILY } from '../../types/ui'

const NAV_ITEMS: { id: ScreenId; icon: React.ElementType; label: string }[] = [
  { id: 'home',     icon: Home,       label: '主页' },
  { id: 'galaxy',   icon: Network,    label: '知识星图' },
  { id: 'search',   icon: Search,     label: '搜索与对话' },
  { id: 'creator',  icon: Sparkles,   label: '灵感创造' },
  { id: 'files',    icon: FolderOpen, label: '文件库' },
  { id: 'focus',    icon: Shield,     label: '专注守护' },
  { id: 'settings', icon: Settings,   label: '设置' },
]

// 设置族 drawer 子菜单
type DrawerKey = 'my-lumos' | 'rights' | 'focus-guard' | 'archive' | 'knowledge' | 'about'

const SETTINGS_DRAWER: {
  key: DrawerKey
  icon: React.ElementType
  label: string
  target: ScreenId
}[] = [
  { key: 'my-lumos',    icon: CircleDot,  label: '我的 LUMOS',  target: 'about' },
  { key: 'rights',      icon: ScrollText, label: '权利清单',     target: 'rights' },
  { key: 'focus-guard', icon: Target,     label: '专注守护',     target: 'about' },
  { key: 'archive',     icon: FileBox,    label: '归档设置',     target: 'settings' },
  { key: 'knowledge',   icon: Lightbulb,  label: '知识与创造',   target: 'about' },
  { key: 'about',       icon: Info,       label: '关于',         target: 'about' },
]

export function Sidebar() {
  const { activeScreen, navigate } = useUIStore()
  const connected = useWsStore(s => s.connected)
  const files = useFilesStore(s => s.files)

  const inSettingsFamily = (SETTINGS_FAMILY as readonly ScreenId[]).includes(activeScreen)

  // 主图标点击：进入设置族时默认落到"权利清单"
  const onTopNavClick = (id: ScreenId) => {
    if (id === 'settings') navigate('rights')
    else navigate(id)
  }

  // drawer 子项激活判断 — 把"关于"等占位项与 about 屏对应
  const activeDrawerKey: DrawerKey | null = (() => {
    if (activeScreen === 'rights') return 'rights'
    if (activeScreen === 'settings') return 'archive'
    if (activeScreen === 'about') return 'about'
    return null
  })()

  return (
    <div style={{ display: 'flex', height: '100%' }}>
    <div
      style={{
        width: 240,
        minWidth: 240,
        height: '100%',
        background: 'var(--bg-surface)',
        borderRight: '1px solid var(--border-subtle)',
        display: 'flex',
        flexDirection: 'column',
        flexShrink: 0,
      }}
    >
      {/* Top: User */}
      <div style={{ padding: '20px 20px 0' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div
            style={{
              width: 32, height: 32,
              borderRadius: '50%',
              background: 'linear-gradient(135deg, var(--lumos-sakura) 0%, var(--lumos-lavender) 100%)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: 13, color: 'var(--lumos-deep)', fontWeight: 500,
            }}
          >
            映
          </div>
          <div>
            <div style={{ fontSize: 14, color: 'var(--text-primary)', fontWeight: 400 }}>映萱</div>
          </div>
          {/* Totem dot */}
          <motion.div
            animate={{ scale: [1, 1.3, 1], opacity: [0.7, 1, 0.7] }}
            transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }}
            style={{
              width: 7, height: 7, borderRadius: '50%',
              background: 'var(--lumos-sakura)',
              boxShadow: '0 0 6px var(--lumos-sakura)',
              marginLeft: 'auto',
            }}
          />
        </div>
      </div>

      {/* Nav */}
      <nav style={{ marginTop: 32, padding: '0 12px', flex: 1, overflowY: 'auto' }}>
        {NAV_ITEMS.map(({ id, icon: Icon, label }) => {
          // settings 图标在设置族任意子页都算激活
          const isActive = id === 'settings' ? inSettingsFamily : activeScreen === id
          return (
            <div
              key={id}
              className={`nav-item${isActive ? ' active' : ''}`}
              onClick={() => onTopNavClick(id)}
            >
              <Icon size={15} strokeWidth={1.5} />
              <span style={{ fontFamily: 'Barlow, Noto Sans SC, sans-serif' }}>{label}</span>
            </div>
          )
        })}
      </nav>

      {/* Bottom: Agent status */}
      <div style={{ padding: '16px 12px 20px' }}>
        <div
          className="liquid-glass"
          style={{
            borderRadius: 'var(--radius-md)',
            padding: '12px 14px',
            border: '1px solid var(--border-subtle)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <motion.div
              animate={{ scale: [1, 1.15, 1] }}
              transition={{ duration: 2.5, repeat: Infinity, ease: 'easeInOut' }}
            >
              <Zap size={13} color="var(--accent-warm)" strokeWidth={1.5} />
            </motion.div>
            <span style={{ fontSize: 11, color: 'var(--text-secondary)' }}>
              LUMOS Agent 运行中
            </span>
          </div>
          <div style={{ marginTop: 4, fontSize: 11, color: 'var(--text-muted)' }}>
            {files.length} 个碎片 · {connected ? (
              <span style={{ color: 'var(--accent-warm)' }}>已连接</span>
            ) : (
              <span style={{ color: 'var(--text-muted)' }}>连接中…</span>
            )}
          </div>
        </div>
      </div>
    </div>

    {/* ── 设置族 二级 drawer ─────────────────────────────── */}
    <AnimatePresence initial={false}>
      {inSettingsFamily && (
        <motion.div
          key="settings-drawer"
          initial={{ width: 0, opacity: 0 }}
          animate={{ width: 200, opacity: 1 }}
          exit={{ width: 0, opacity: 0 }}
          transition={{ duration: 0.28, ease: [0.4, 0, 0.2, 1] }}
          style={{
            height: '100%',
            background: 'var(--lumos-deep)',
            borderRight: '1px solid var(--border-subtle)',
            overflow: 'hidden',
            flexShrink: 0,
          }}
        >
          <div style={{ width: 200, padding: '28px 14px 20px', height: '100%', display: 'flex', flexDirection: 'column' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', padding: '0 10px 14px', letterSpacing: 0.4 }}>
              设置
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              {SETTINGS_DRAWER.map(({ key, icon: Icon, label, target }) => {
                const active = key === activeDrawerKey
                return (
                  <button
                    key={key}
                    onClick={() => navigate(target)}
                    style={{
                      display: 'flex', alignItems: 'center', gap: 10,
                      padding: '9px 12px',
                      borderRadius: 8,
                      background: active ? 'rgba(255,255,255,0.04)' : 'transparent',
                      color: active ? 'var(--text-primary)' : 'var(--text-muted)',
                      border: 'none', cursor: 'pointer',
                      transition: 'all 0.25s cubic-bezier(0.4,0,0.2,1)',
                      fontSize: 12.5,
                      fontFamily: 'Barlow, Noto Sans SC, sans-serif',
                      textAlign: 'left',
                      position: 'relative',
                    }}
                    onMouseEnter={e => {
                      if (!active) (e.currentTarget as HTMLButtonElement).style.background = 'rgba(255,255,255,0.02)'
                    }}
                    onMouseLeave={e => {
                      if (!active) (e.currentTarget as HTMLButtonElement).style.background = 'transparent'
                    }}
                  >
                    <Icon size={13} strokeWidth={1.5} style={{ opacity: active ? 0.9 : 0.55 }} />
                    <span style={{ flex: 1 }}>{label}</span>
                    {active && (
                      <motion.span
                        layoutId="drawer-active-dot"
                        style={{
                          width: 6, height: 6, borderRadius: '50%',
                          background: 'var(--accent-warm)',
                          boxShadow: '0 0 6px var(--accent-warm)',
                        }}
                      />
                    )}
                  </button>
                )
              })}
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
    </div>
  )
}
