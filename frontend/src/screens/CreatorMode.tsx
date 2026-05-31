import { useState } from 'react'
import { motion } from 'motion/react'
import { Sparkles, Shuffle, BookOpen, Download } from 'lucide-react'
import { FadeUp } from '../components/shared/FadeUp'
import { useFilesStore } from '../store/filesStore'

const MOCK_CONNECTIONS = [
  {
    text: '「认知负荷理论」与「渐进式信息披露」之间存在强烈的设计原则共鸣。两者都主张将复杂性延迟呈现，避免用户认知过载。',
    sources: ['认知负荷.pdf', '渐进式UX设计.md'],
  },
  {
    text: '「费曼学习法」与「间隔重复记忆」可以组合为一套知识内化系统：先用费曼法简化概念，再用间隔复习巩固长期记忆。',
    sources: ['费曼笔记.txt', '记忆科学研究.pdf'],
  },
  {
    text: '「系统思考」框架与「用户旅程图」在本质上都是建立反馈循环的工具——前者关注系统，后者关注体验流。',
    sources: ['系统思考入门.txt', '用户旅程模板.png'],
  },
]

export function CreatorMode() {
  const files = useFilesStore(s => s.files)
  const [draft, setDraft] = useState('')
  const [pinnedInsights, setPinnedInsights] = useState<number[]>([])
  const [connections, setConnections] = useState(MOCK_CONNECTIONS)

  function pinInsight(i: number) {
    setPinnedInsights(prev => prev.includes(i) ? prev.filter(x => x !== i) : [...prev, i])
  }

  function shuffleConnections() {
    setConnections(prev => [...prev].sort(() => Math.random() - 0.5))
  }

  return (
    <div
      style={{
        height: '100%', overflowY: 'auto',
        padding: '32px 40px 40px', background: 'var(--bg-base)',
      }}
    >
      {/* Hero */}
      <FadeUp>
        <h1 className="heading-serif" style={{ fontSize: 32 }}>灵感创造</h1>
        <p className="body-barlow" style={{ marginTop: 8, fontSize: 16 }}>
          打破线性思维，让知识碰撞出新的可能。
        </p>
      </FadeUp>

      {/* Three Column */}
      <FadeUp delay={0.2}>
        <div
          style={{
            marginTop: 32,
            display: 'grid',
            gridTemplateColumns: '1fr 1fr 1fr',
            gap: 24,
            alignItems: 'start',
          }}
        >
          {/* Column 1: AI Inspiration */}
          <div
            className="liquid-glass-creator"
            style={{ borderRadius: 20, padding: 24 }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 20 }}>
              <Sparkles size={14} color="var(--accent-creator)" strokeWidth={1.5} />
              <span className="heading-serif" style={{ fontSize: 16, color: 'var(--accent-creator)' }}>
                AI 灵感碰撞
              </span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              {connections.map((c, i) => (
                <motion.div
                  key={i}
                  className="liquid-glass"
                  style={{
                    borderRadius: 16, padding: 18,
                    border: pinnedInsights.includes(i) ? '1px solid var(--border-creator)' : '1px solid transparent',
                  }}
                  layout
                >
                  <p style={{ fontSize: 12, color: 'var(--text-primary)', lineHeight: 1.7, marginBottom: 12 }}>
                    {c.text}
                  </p>
                  <div style={{ display: 'flex', gap: 6, marginBottom: 12 }}>
                    {c.sources.map((s, j) => (
                      <span key={j} className="badge-creator badge" style={{ fontSize: 10 }}>
                        {s}
                      </span>
                    ))}
                  </div>
                  <div style={{ display: 'flex', gap: 6 }}>
                    <button className="btn-secondary" style={{ fontSize: 10 }}>展开</button>
                    <button className="btn-secondary" style={{ fontSize: 10 }}>换一组</button>
                    <button
                      onClick={() => pinInsight(i)}
                      style={{
                        fontSize: 10, padding: '4px 10px',
                        borderRadius: 9999, border: 'none', cursor: 'pointer',
                        background: pinnedInsights.includes(i) ? 'rgba(183,245,194,0.2)' : 'transparent',
                        color: pinnedInsights.includes(i) ? 'var(--accent-creator)' : 'var(--text-muted)',
                        fontFamily: 'Barlow',
                      }}
                    >
                      {pinnedInsights.includes(i) ? '已收藏 ★' : '收藏'}
                    </button>
                  </div>
                </motion.div>
              ))}
            </div>

            <button
              className="btn-creator"
              style={{ marginTop: 16, width: '100%', justifyContent: 'center' }}
              onClick={shuffleConnections}
            >
              <Shuffle size={13} strokeWidth={1.5} />
              随机碰撞
            </button>
          </div>

          {/* Column 2: Theme Mix */}
          <div
            className="liquid-glass-creator"
            style={{ borderRadius: 20, padding: 24 }}
          >
            <div style={{ marginBottom: 20 }}>
              <span className="heading-serif" style={{ fontSize: 16, color: 'var(--text-primary)' }}>
                指定混搭
              </span>
            </div>

            {/* Cluster mini-blooms */}
            <p style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 12 }}>
              拖入 2-3 个知识簇，AI 发现跨域关联
            </p>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 16 }}>
              {['用户研究', '认知心理', '前端技术', '交互设计', '产品策略', '数据分析'].map((c, i) => (
                <motion.button
                  key={i}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.96 }}
                  className="badge"
                  style={{
                    background: `rgba(${i % 2 === 0 ? '183,245,194' : '125,151,244'}, 0.1)`,
                    border: `1px solid ${i % 2 === 0 ? 'var(--border-creator)' : 'var(--border-cool)'}`,
                    color: i % 2 === 0 ? 'var(--accent-creator)' : 'var(--accent-cool)',
                    cursor: 'pointer', fontSize: 11,
                  }}
                >
                  {c}
                </motion.button>
              ))}
            </div>

            {/* Drop zone */}
            <div
              style={{
                borderRadius: 16, padding: 24,
                border: '1px dashed var(--border-creator)',
                background: 'rgba(183,245,194,0.03)',
                textAlign: 'center', minHeight: 100,
                display: 'flex', flexDirection: 'column',
                alignItems: 'center', justifyContent: 'center', gap: 8,
              }}
            >
              <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>拖入簇 · 开始混搭</p>
            </div>

            <button className="btn-creator" style={{ marginTop: 16, width: '100%', justifyContent: 'center' }}>
              开始混搭 →
            </button>

            {/* File list as source */}
            <div style={{ marginTop: 16 }}>
              <p style={{ fontSize: 10, color: 'var(--text-muted)', marginBottom: 8 }}>来自你的知识库</p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                {files.slice(0, 4).map((f, i) => (
                  <div
                    key={i}
                    className="liquid-glass"
                    style={{
                      borderRadius: 8, padding: '6px 10px',
                      display: 'flex', alignItems: 'center', gap: 8,
                    }}
                  >
                    <BookOpen size={11} color="var(--accent-creator)" strokeWidth={1.5} />
                    <span className="mono-tag" style={{ fontSize: 10, color: 'var(--text-secondary)', flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {f.name}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Column 3: Writing Space */}
          <div
            className="liquid-glass"
            style={{ borderRadius: 20, padding: 24, minHeight: 500 }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
              <span className="heading-serif" style={{ fontSize: 16 }}>开始表达</span>
              <button className="btn-secondary" style={{ fontSize: 10 }}>
                <Download size={10} /> 导出笔记
              </button>
            </div>

            {/* Pinned references */}
            {pinnedInsights.length > 0 && (
              <div style={{ marginBottom: 14 }}>
                <p style={{ fontSize: 10, color: 'var(--text-muted)', marginBottom: 6 }}>已收藏灵感</p>
                {pinnedInsights.map(i => (
                  <div
                    key={i}
                    className="liquid-glass-creator"
                    style={{ borderRadius: 8, padding: '6px 10px', marginBottom: 4 }}
                  >
                    <p style={{ fontSize: 10, color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                      {connections[i]?.text.slice(0, 60)}…
                    </p>
                  </div>
                ))}
              </div>
            )}

            {/* Editor */}
            <textarea
              value={draft}
              onChange={e => setDraft(e.target.value)}
              placeholder="在这里开始写作…&#10;&#10;支持 Markdown 格式"
              style={{
                width: '100%', minHeight: 320,
                background: 'transparent', border: 'none', outline: 'none',
                resize: 'vertical',
                fontSize: 13, color: 'var(--text-primary)',
                fontFamily: 'Barlow, Noto Sans SC, sans-serif', fontWeight: 300,
                lineHeight: 1.8,
              }}
            />
          </div>
        </div>
      </FadeUp>

      {/* Bottom bar */}
      <div
        style={{
          marginTop: 24,
          padding: '12px 20px',
          borderRadius: 'var(--radius-md)',
          background: 'rgba(183,245,194,0.04)',
          border: '1px solid var(--border-creator)',
          fontSize: 11, color: 'var(--text-muted)',
          display: 'flex', alignItems: 'center', gap: 8,
        }}
      >
        <Sparkles size={11} color="var(--accent-creator)" />
        创造模式已激活 · 知识被重新组织为灵感视图 · {connections.length} 个跨域连接已发现
      </div>
    </div>
  )
}
