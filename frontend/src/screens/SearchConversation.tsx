import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'motion/react'
import { Search, Mic, Send, Sparkles, ExternalLink } from 'lucide-react'
import { FadeUp } from '../components/shared/FadeUp'
import { GlassCard } from '../components/shared/GlassCard'
import { useFilesStore } from '../store/filesStore'

interface Message {
  id: number
  role: 'user' | 'agent'
  text: string
  files?: string[]
}

const SUGGESTIONS = [
  '我之前保存过关于交互设计的内容',
  '哪些碎片我很久没看了',
  '帮我对比两个主题',
]

const MOCK_RESPONSES: Record<string, string> = {
  default: '根据你的知识库，我找到了一些相关内容。让我为你整理一下……',
  compare: '好的，我来帮你对比这两个主题。从你保存的内容来看，它们在方法论上有明显交集，但侧重点不同……',
  cold: '你有 12 个碎片超过 30 天未访问。其中「前端性能优化」和「CSS 架构」相关的笔记最久未被查看，建议回顾一下。',
}

let msgId = 0

export function SearchConversation() {
  const files = useFilesStore(s => s.files)
  const [query, setQuery] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [searching, setSearching] = useState(false)
  const [mode, setMode] = useState<'idle' | 'search' | 'chat'>('idle')
  const inputRef = useRef<HTMLInputElement>(null)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  function submit(text: string) {
    if (!text.trim()) return
    setMode('chat')
    const userMsg: Message = { id: ++msgId, role: 'user', text }
    setMessages(prev => [...prev, userMsg])
    setQuery('')
    setSearching(true)

    const isCompare = text.includes('对比')
    const isCold = text.includes('久没看') || text.includes('冷')
    const responseText = isCompare ? MOCK_RESPONSES.compare : isCold ? MOCK_RESPONSES.cold : MOCK_RESPONSES.default

    const relatedFiles = files.slice(0, 2).map(f => f.name)

    setTimeout(() => {
      setSearching(false)
      const agentMsg: Message = {
        id: ++msgId,
        role: 'agent',
        text: responseText,
        files: relatedFiles,
      }
      setMessages(prev => [...prev, agentMsg])
    }, 900)
  }

  return (
    <div
      style={{
        height: '100%', display: 'flex', flexDirection: 'column',
        background: 'var(--bg-base)', overflow: 'hidden',
      }}
    >
      {/* Scrollable content */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '32px 0' }}>
        <div style={{ maxWidth: 720, margin: '0 auto', padding: '0 24px' }}>

          {/* Hero */}
          {mode === 'idle' && (
            <FadeUp>
              <h1 className="heading-serif" style={{ fontSize: 28, textAlign: 'center', marginBottom: 8 }}>
                在你的知识宇宙中搜索
              </h1>
              <p className="body-barlow" style={{ textAlign: 'center', marginBottom: 32 }}>
                支持关键词搜索、语义提问、或与 AI 对话探索知识
              </p>

              {/* Suggestion pills */}
              <div>
                <p style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 10, textAlign: 'center' }}>
                  试试问我
                </p>
                <div style={{ display: 'flex', gap: 8, justifyContent: 'center', flexWrap: 'wrap' }}>
                  {SUGGESTIONS.map((s, i) => (
                    <motion.button
                      key={i}
                      className="liquid-glass"
                      style={{
                        borderRadius: 9999, padding: '7px 16px', fontSize: 12,
                        color: 'var(--text-secondary)', cursor: 'pointer', border: 'none',
                        fontFamily: 'Barlow, Noto Sans SC, sans-serif',
                      }}
                      whileHover={{ scale: 1.02 }}
                      onClick={() => { setQuery(s); inputRef.current?.focus() }}
                    >
                      {s}
                    </motion.button>
                  ))}
                </div>
              </div>
            </FadeUp>
          )}

          {/* Messages */}
          <AnimatePresence mode="popLayout">
            {messages.map((msg) => (
              <motion.div
                key={msg.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
                style={{
                  display: 'flex',
                  justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                  marginBottom: 16,
                }}
              >
                {msg.role === 'user' ? (
                  <GlassCard
                    style={{
                      borderRadius: 16, padding: '12px 18px',
                      maxWidth: '70%',
                    }}
                  >
                    <p style={{ fontSize: 14, color: 'var(--text-primary)', lineHeight: 1.6 }}>
                      {msg.text}
                    </p>
                  </GlassCard>
                ) : (
                  <GlassCard
                    variant="warm"
                    style={{ borderRadius: 16, padding: '14px 18px', maxWidth: '85%' }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 8 }}>
                      <Sparkles size={11} color="var(--accent-warm)" strokeWidth={1.5} />
                      <span style={{ fontSize: 10, color: 'var(--accent-warm)', fontFamily: 'Barlow' }}>LUMOS</span>
                    </div>
                    <p style={{ fontSize: 14, color: 'rgba(232,236,245,0.8)', lineHeight: 1.7 }}>
                      {msg.text}
                    </p>
                    {msg.files && msg.files.length > 0 && (
                      <div style={{ marginTop: 12, display: 'flex', flexDirection: 'column', gap: 6 }}>
                        {msg.files.map((f, i) => (
                          <div
                            key={i}
                            className="liquid-glass"
                            style={{
                              borderRadius: 10, padding: '8px 12px',
                              display: 'flex', alignItems: 'center', gap: 8,
                            }}
                          >
                            <span style={{ fontSize: 12, color: 'var(--text-secondary)', flex: 1 }}>{f}</span>
                            <button className="btn-secondary" style={{ fontSize: 10, padding: '3px 8px' }}>
                              <ExternalLink size={10} /> 打开
                            </button>
                          </div>
                        ))}
                      </div>
                    )}
                  </GlassCard>
                )}
              </motion.div>
            ))}
          </AnimatePresence>

          {/* Typing indicator */}
          {searching && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              style={{ display: 'flex', gap: 5, padding: '8px 0', marginBottom: 16 }}
            >
              {[0, 1, 2].map(i => (
                <motion.div
                  key={i}
                  animate={{ y: [0, -4, 0] }}
                  transition={{ duration: 0.6, repeat: Infinity, delay: i * 0.12 }}
                  style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--accent-warm)', opacity: 0.6 }}
                />
              ))}
            </motion.div>
          )}

          <div ref={bottomRef} />
        </div>
      </div>

      {/* Fixed input bar */}
      <div style={{ padding: '16px 24px', borderTop: '1px solid var(--border-subtle)' }}>
        <div style={{ maxWidth: 720, margin: '0 auto' }}>
          <div
            className="liquid-glass-warm"
            style={{
              borderRadius: 9999, height: 52, padding: '0 20px',
              display: 'flex', alignItems: 'center', gap: 12,
            }}
          >
            <Search size={16} color="var(--text-muted)" strokeWidth={1.5} />
            <input
              ref={inputRef}
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && submit(query)}
              placeholder="输入关键词、提问、或语音搜索…"
              style={{
                flex: 1, background: 'transparent', border: 'none', outline: 'none',
                fontSize: 14, color: 'var(--text-primary)',
                fontFamily: 'Barlow, Noto Sans SC, sans-serif', fontWeight: 300,
              }}
            />
            <Mic size={16} color="var(--text-muted)" strokeWidth={1.5} style={{ cursor: 'pointer' }} />
            <button
              onClick={() => submit(query)}
              style={{
                width: 32, height: 32, borderRadius: '50%',
                background: query.trim() ? 'rgba(255,126,170,0.3)' : 'transparent',
                border: 'none', cursor: 'pointer', display: 'flex',
                alignItems: 'center', justifyContent: 'center',
                transition: 'all 200ms',
              }}
            >
              <Send size={14} color={query.trim() ? 'var(--accent-warm)' : 'var(--text-muted)'} strokeWidth={1.5} />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
