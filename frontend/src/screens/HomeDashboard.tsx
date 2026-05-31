import { motion } from 'motion/react'
import { Sparkles, BookOpen, ChevronRight, ArrowRight } from 'lucide-react'
import { BlurText } from '../components/shared/BlurText'
import { FadeUp } from '../components/shared/FadeUp'
import { GlassCard } from '../components/shared/GlassCard'
import { MiniConstellation } from '../components/shared/MiniConstellation'
import { useFilesStore } from '../store/filesStore'
import { useUIStore } from '../store/uiStore'
import { timeOfDayGreeting, fileName } from '../lib/utils'

const MOCK_INSIGHTS = [
  {
    icon: '📊',
    text: '「用户研究方法」簇利用率本周提升 40%，正成为你的知识热区。而「前端技术」簇已 12 天无人问津 — 要回顾一下吗？',
    actions: ['查看星图', '回顾冷区'],
    variant: 'warm' as const,
  },
  {
    icon: '🔗',
    text: '「交互设计」和「认知心理学」之间发现 3 个潜在关联。',
    actions: ['建立连接', '忽略'],
    variant: 'cool' as const,
  },
  {
    icon: '🛡',
    text: '窗口切换频率偏高（28次/h），建议开启专注守护。',
    actions: ['开启守护'],
    variant: 'warm' as const,
  },
]

export function HomeDashboard() {
  const files = useFilesStore(s => s.files)
  const kbStats = useFilesStore(s => s.stats)
  const navigate = useUIStore(s => s.navigate)

  const recentFiles = files.slice(0, 5)
  const knowledgeCard = files[0]

  const stats = [
    { value: kbStats?.file_count ?? files.length, label: '知识碎片', color: 'var(--accent-warm)' },
    { value: kbStats?.cluster_count ?? '—', label: '知识簇', color: 'var(--accent-cool)' },
    { value: kbStats?.graph_count ?? '—', label: '图谱版本', color: 'var(--accent-warm)' },
    { value: 3, label: '今日灵感', color: 'var(--accent-creator)' },
  ]

  return (
    <div
      style={{
        height: '100%',
        overflowY: 'auto',
        padding: '32px 40px 40px',
        background: 'var(--bg-base)',
      }}
    >
      {/* Greeting */}
      <div>
        <h1
          className="heading-serif"
          style={{ fontSize: 36 }}
        >
          <BlurText text={`${timeOfDayGreeting()}，映萱`} />
        </h1>
        <FadeUp delay={0.3}>
          <p className="body-barlow" style={{ marginTop: 10, fontSize: 16 }}>
            你的知识宇宙正在安静地成长。
          </p>
        </FadeUp>
      </div>

      {/* Stats Row */}
      <FadeUp delay={0.4}>
        <div
          style={{
            marginTop: 32,
            display: 'grid',
            gridTemplateColumns: 'repeat(4, 1fr)',
            gap: 16,
          }}
        >
          {stats.map((s, i) => (
            <GlassCard
              key={i}
              style={{ borderRadius: 16, padding: 20 }}
            >
              <div style={{ fontSize: 28, fontWeight: 300, color: s.color, fontFamily: 'Instrument Serif, serif', fontStyle: 'italic' }}>
                {s.value}
              </div>
              <div style={{ marginTop: 4, fontSize: 12, color: 'var(--text-secondary)' }}>
                {s.label}
              </div>
            </GlassCard>
          ))}
        </div>
      </FadeUp>

      {/* Two Column */}
      <FadeUp delay={0.5}>
        <div
          style={{
            marginTop: 32,
            display: 'grid',
            gridTemplateColumns: '1fr 400px',
            gap: 24,
          }}
        >
          {/* LEFT: Agent Feed */}
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 16 }}>
              <Sparkles size={14} color="var(--accent-warm)" strokeWidth={1.5} />
              <span style={{ fontSize: 12, color: 'var(--text-secondary)', fontFamily: 'Barlow' }}>
                今日洞察
              </span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {MOCK_INSIGHTS.map((ins, i) => (
                <motion.div
                  key={i}
                  className={`liquid-glass-${ins.variant === 'cool' ? 'cool' : 'warm'} animate-warm-border`}
                  style={{ borderRadius: 16, padding: 20 }}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.6 + i * 0.1 }}
                >
                  <p style={{ fontSize: 13, color: 'var(--text-primary)', lineHeight: 1.7 }}>
                    {ins.icon} {ins.text}
                  </p>
                  <div style={{ marginTop: 12, display: 'flex', gap: 8 }}>
                    {ins.actions.map((a, j) => (
                      <button
                        key={j}
                        className={j === 0 ? 'btn-primary' : 'btn-secondary'}
                        style={{ fontSize: 12, padding: '6px 14px' }}
                      >
                        {a}
                      </button>
                    ))}
                  </div>
                </motion.div>
              ))}
            </div>
          </div>

          {/* RIGHT: Knowledge Card + Recent Activity */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            {/* Knowledge Card */}
            <GlassCard
              variant="warm"
              style={{
                borderRadius: 20,
                padding: 20,
                borderLeft: '3px solid var(--accent-warm)',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
                <BookOpen size={14} color="var(--accent-warm)" strokeWidth={1.5} />
                <span style={{ fontSize: 12, color: 'var(--accent-warm)', fontFamily: 'Barlow' }}>
                  今日知识卡片
                </span>
              </div>
              {knowledgeCard ? (
                <>
                  <div style={{ fontSize: 14, color: 'var(--text-primary)', fontWeight: 400, marginBottom: 6 }}>
                    {knowledgeCard.name}
                  </div>
                  <p style={{ fontSize: 12, color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                    {knowledgeCard.summary?.slice(0, 100)}…
                  </p>
                </>
              ) : (
                <>
                  <div style={{ fontSize: 14, color: 'var(--text-primary)', fontWeight: 400, marginBottom: 6 }}>
                    设计系统的认知基础
                  </div>
                  <p style={{ fontSize: 12, color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                    格式塔理论认为，用户感知界面时倾向于将相似元素归组，这是设计一致性的神经学基础…
                  </p>
                </>
              )}
              <div style={{ marginTop: 14, display: 'flex', gap: 8 }}>
                <button className="btn-primary" style={{ fontSize: 11, padding: '5px 12px' }}>查看原文</button>
                <button className="btn-secondary" style={{ fontSize: 11 }}>下一张</button>
                <button className="btn-secondary" style={{ fontSize: 11 }}>加入表达</button>
              </div>
            </GlassCard>

            {/* Recent Activity */}
            <GlassCard style={{ borderRadius: 16, padding: 20 }}>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 12, fontFamily: 'Barlow' }}>
                最近归档
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {(recentFiles.length > 0 ? recentFiles : Array(5).fill(null)).map((f, i) => (
                  <div
                    key={i}
                    style={{
                      display: 'flex', alignItems: 'center', gap: 10,
                      padding: '6px 0',
                      borderBottom: i < 4 ? '1px solid var(--border-subtle)' : 'none',
                    }}
                  >
                    <div
                      style={{
                        width: 6, height: 6, borderRadius: '50%', flexShrink: 0,
                        background: i % 2 === 0 ? 'var(--accent-warm)' : 'var(--accent-cool)',
                        opacity: 0.7,
                      }}
                    />
                    <span
                      className="mono-tag"
                      style={{ fontSize: 11, color: 'var(--text-secondary)', flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
                    >
                      {f ? fileName(f.path) : `示例文件 ${i + 1}.txt`}
                    </span>
                    <ChevronRight size={11} color="var(--text-muted)" />
                  </div>
                ))}
              </div>
            </GlassCard>
          </div>
        </div>
      </FadeUp>

      {/* Mini Graph */}
      <FadeUp delay={0.7}>
        <GlassCard
          style={{ marginTop: 32, borderRadius: 24, padding: 24, height: 280, position: 'relative', overflow: 'hidden' }}
        >
          {/* Background gradient */}
          <div style={{
            position: 'absolute', inset: 0,
            background: 'radial-gradient(ellipse at 50% 50%, rgba(255,126,170,0.05) 0%, transparent 70%)',
            pointerEvents: 'none',
          }} />

          <div style={{ position: 'absolute', top: 24, left: 24, zIndex: 2 }}>
            <span className="heading-serif" style={{ fontSize: 18 }}>知识星图</span>
          </div>

          <div style={{ position: 'absolute', top: 20, right: 20, display: 'flex', gap: 8, zIndex: 2 }}>
            <button
              className="btn-secondary"
              style={{ fontSize: 11 }}
              onClick={() => navigate('galaxy')}
            >
              进入全屏 <ArrowRight size={11} />
            </button>
            <button
              className="btn-creator"
              style={{ fontSize: 11, padding: '5px 14px' }}
              onClick={() => navigate('creator')}
            >
              切换创造模式 ✨
            </button>
          </div>

          <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%', paddingTop: 20 }}>
            <MiniConstellation files={files} width={700} height={200} />
          </div>
        </GlassCard>
      </FadeUp>
    </div>
  )
}
