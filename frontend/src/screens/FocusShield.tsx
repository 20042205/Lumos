import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'motion/react'
import { Shield, Eye } from 'lucide-react'
import { FadeUp } from '../components/shared/FadeUp'
import { GlassCard } from '../components/shared/GlassCard'

const INITIAL_SECONDS = 0

interface LogEntry {
  time: string
  text: string
}

const MOCK_LOG: LogEntry[] = [
  { time: '17:23', text: '屏蔽微信通知（项目群）' },
  { time: '17:19', text: '窗口切换频率↓，专注度提升' },
  { time: '17:15', text: 'Totem 冷蓝常亮' },
  { time: '17:02', text: '开始屏蔽' },
]

function formatTime(s: number) {
  const h = Math.floor(s / 3600)
  const m = Math.floor((s % 3600) / 60)
  const sec = s % 60
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}`
}

export function FocusShield() {
  const [running, setRunning] = useState(false)
  const [seconds, setSeconds] = useState(INITIAL_SECONDS)
  const [permeability, setPermeability] = useState(50)
  const [log, setLog] = useState<LogEntry[]>([])
  const interval = useRef<ReturnType<typeof setInterval> | null>(null)

  useEffect(() => {
    if (running) {
      interval.current = setInterval(() => {
        setSeconds(s => s + 1)
      }, 1000)
    } else {
      if (interval.current) clearInterval(interval.current)
    }
    return () => { if (interval.current) clearInterval(interval.current) }
  }, [running])

  function start() {
    setRunning(true)
    const now = new Date()
    const timeStr = `${String(now.getHours()).padStart(2,'0')}:${String(now.getMinutes()).padStart(2,'0')}`
    setLog(prev => [{ time: timeStr, text: '开始专注守护' }, ...prev])
  }

  function pause() { setRunning(false) }

  function end() {
    setRunning(false)
    setSeconds(0)
    setLog([])
  }

  return (
    <div
      style={{
        height: '100%', overflow: 'auto',
        background: 'var(--bg-base)',
        position: 'relative',
      }}
    >
      {/* Cool blue aurora bg */}
      <div
        style={{
          position: 'absolute', inset: 0, pointerEvents: 'none',
          background: 'radial-gradient(ellipse at 50% 30%, rgba(125,151,244,0.06) 0%, transparent 60%)',
        }}
      />

      <div style={{ position: 'relative', padding: '48px 40px 40px' }}>
        {/* Hero: Breathing circles + timer */}
        <FadeUp>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 0 }}>
            {/* Concentric rings */}
            <div style={{ position: 'relative', width: 240, height: 240, marginBottom: 32 }}>
              {[0, 1, 2].map((i) => (
                <motion.div
                  key={i}
                  animate={{
                    scale: running ? [1, 1.06 + i * 0.03, 1] : 1,
                    opacity: running ? [0.3 - i * 0.08, 0.6 - i * 0.1, 0.3 - i * 0.08] : 0.2 - i * 0.05,
                  }}
                  transition={{ duration: 4, repeat: running ? Infinity : 0, delay: i * 0.3, ease: 'easeInOut' }}
                  style={{
                    position: 'absolute',
                    top: '50%', left: '50%',
                    transform: 'translate(-50%, -50%)',
                    width: 240 - i * 50,
                    height: 240 - i * 50,
                    borderRadius: '50%',
                    border: `1px solid var(--accent-cool)`,
                    boxShadow: `0 0 ${20 + i * 8}px rgba(125,151,244,0.${15 - i * 4})`,
                  }}
                />
              ))}
              <div
                style={{
                  position: 'absolute', top: '50%', left: '50%',
                  transform: 'translate(-50%, -50%)',
                  textAlign: 'center',
                }}
              >
                <span className="heading-serif" style={{ fontSize: 22, color: 'var(--accent-cool)', display: 'block' }}>
                  {running ? '深度专注' : '准备就绪'}
                </span>
              </div>
            </div>

            {/* Timer */}
            <motion.div
              className="heading-serif"
              style={{ fontSize: 52, color: 'var(--text-primary)', letterSpacing: -2 }}
              animate={{ opacity: running ? [0.9, 1, 0.9] : 1 }}
              transition={{ duration: 2, repeat: running ? Infinity : 0 }}
            >
              {formatTime(seconds)}
            </motion.div>

            <p className="body-barlow" style={{ marginTop: 8, fontSize: 16 }}>
              {seconds > 0
                ? `已持续 ${Math.floor(seconds / 3600)} 小时 ${Math.floor((seconds % 3600) / 60)} 分钟`
                : '点击开始进入专注状态'}
            </p>
          </div>
        </FadeUp>

        {/* Two Column */}
        <FadeUp delay={0.3}>
          <div
            style={{
              marginTop: 40,
              display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 32,
            }}
          >
            {/* Left: Agent Log */}
            <GlassCard
              variant="cool"
              style={{ borderRadius: 20, padding: 24 }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 20 }}>
                <Shield size={14} color="var(--accent-cool)" strokeWidth={1.5} />
                <span style={{ fontSize: 13, color: 'var(--accent-cool)', fontFamily: 'Barlow' }}>守护日志</span>
              </div>

              <AnimatePresence mode="popLayout">
                {(log.length > 0 ? log : MOCK_LOG).map((entry, i) => (
                  <motion.div
                    key={entry.time + entry.text}
                    initial={{ opacity: 0, x: -8 }}
                    animate={{ opacity: 1, x: 0 }}
                    style={{
                      display: 'flex', gap: 12, paddingBottom: 12,
                      borderBottom: i < 3 ? '1px solid var(--border-subtle)' : 'none',
                      marginBottom: i < 3 ? 12 : 0,
                    }}
                  >
                    <span className="mono-tag" style={{ fontSize: 11, color: 'var(--accent-cool)', opacity: 0.7, flexShrink: 0 }}>
                      {entry.time}
                    </span>
                    <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{entry.text}</span>
                  </motion.div>
                ))}
              </AnimatePresence>

              <button className="btn-secondary" style={{ marginTop: 12, fontSize: 11, display: 'flex', alignItems: 'center', gap: 5 }}>
                <Eye size={11} /> 查看被屏蔽内容 (12)
              </button>
            </GlassCard>

            {/* Right: Controls */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
              <GlassCard style={{ borderRadius: 20, padding: 24 }}>
                <div style={{ marginBottom: 20 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10 }}>
                    <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>数字渗透率</span>
                    <span style={{ fontSize: 13, color: 'var(--accent-cool)' }}>{permeability}%</span>
                  </div>
                  <input
                    type="range" min={0} max={100} value={permeability}
                    onChange={e => setPermeability(Number(e.target.value))}
                    style={{
                      width: '100%', accentColor: 'var(--accent-cool)',
                      cursor: 'pointer',
                    }}
                  />
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 4 }}>
                    <span style={{ fontSize: 10, color: 'var(--text-muted)' }}>完全隔离</span>
                    <span style={{ fontSize: 10, color: 'var(--text-muted)' }}>完全开放</span>
                  </div>
                </div>
              </GlassCard>

              <GlassCard variant="cool" style={{ borderRadius: 16, padding: 20 }}>
                <p style={{ fontSize: 12, color: 'var(--text-secondary)', lineHeight: 1.7 }}>
                  💡 建议开启 90 分钟番茄钟。你在上午 10-12 点的专注评分最高（8.7/10）。
                </p>
              </GlassCard>
            </div>
          </div>
        </FadeUp>
      </div>

      {/* Bottom bar */}
      <div
        style={{
          position: 'fixed', bottom: 0, left: 240, right: 0,
          padding: '12px 40px',
          background: 'rgba(18,16,14,0.9)',
          backdropFilter: 'blur(20px)',
          borderTop: '1px solid var(--border-subtle)',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          zIndex: 10,
        }}
      >
        <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>
          今日专注 3h12m · 屏蔽 47 条 · 评分 8.2
        </span>
        <div style={{ display: 'flex', gap: 10 }}>
          {running ? (
            <button className="btn-secondary" style={{ fontSize: 12 }} onClick={pause}>暂停</button>
          ) : (
            <button
              className="btn-primary"
              style={{ fontSize: 12, borderColor: 'var(--border-cool)', background: 'rgba(125,151,244,0.15)', color: 'var(--accent-cool)' }}
              onClick={start}
            >
              {seconds > 0 ? '继续' : '开始专注'}
            </button>
          )}
          {seconds > 0 && (
            <button className="btn-secondary" style={{ fontSize: 12 }} onClick={end}>结束专注</button>
          )}
        </div>
      </div>
    </div>
  )
}
