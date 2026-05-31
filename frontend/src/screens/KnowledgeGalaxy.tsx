import { useState, useRef, useCallback, useEffect } from 'react'
import { motion } from 'motion/react'
import { ArrowLeft, Maximize2, Download, ChevronDown } from 'lucide-react'
import { useUIStore } from '../store/uiStore'
import { useFilesStore } from '../store/filesStore'

function formatGraphName(filename: string): string {
  const granMatch = filename.match(/granularity(\d+)/)
  if (granMatch) {
    const val = parseInt(granMatch[1]) / 10
    return `颗粒度 ${val.toFixed(1)}`
  }
  const tsMatch = filename.match(/(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})/)
  if (tsMatch) {
    return `${tsMatch[2]}-${tsMatch[3]} ${tsMatch[4]}:${tsMatch[5]}`
  }
  return filename.replace('lumos_graph_', '').replace('.html', '')
}

type GraphMode = 'outliner' | 'focus' | 'latest' | 'timeline'

const MODE_TABS: { key: GraphMode; label: string; short: string }[] = [
  { key: 'outliner', label: '大纲', short: 'Outliner' },
  { key: 'focus',    label: '聚焦', short: 'Focus' },
  { key: 'latest',   label: '最新', short: 'Latest' },
  { key: 'timeline', label: '时间轴', short: 'Timeline' },
]

export function KnowledgeGalaxy() {
  const navigate = useUIStore(s => s.navigate)
  const graphFiles = useFilesStore(s => s.graphFiles)
  const stats = useFilesStore(s => s.stats)
  const [selectedGraph, setSelectedGraph] = useState(0)
  const [mode, setMode] = useState<GraphMode>('outliner')
  const iframeRef = useRef<HTMLIFrameElement>(null)

  const currentGraph = graphFiles[selectedGraph]
  // 不带 #hash —— 切 tab 不重挂 iframe，纯靠 postMessage 切模式
  const graphSrc = currentGraph ? `/graph/${currentGraph}` : null

  const sendMode = useCallback((newMode: GraphMode) => {
    setMode(newMode)
    if (iframeRef.current?.contentWindow) {
      iframeRef.current.contentWindow.postMessage(
        { type: 'mode', mode: newMode },
        '*',
      )
    }
  }, [])

  const handleIframeLoad = useCallback(() => {
    if (iframeRef.current?.contentWindow) {
      iframeRef.current.contentWindow.postMessage(
        { type: 'mode', mode },
        '*',
      )
    }
  }, [mode])

  // D3 → React 反向同步: 点节点跳 Focus 时同步 Tab 高亮
  useEffect(() => {
    const onMessage = (e: MessageEvent) => {
      if (!e.data || typeof e.data !== 'object') return
      if (e.data.type === 'modeChanged' && e.data.mode) {
        setMode(e.data.mode as GraphMode)
      }
    }
    window.addEventListener('message', onMessage)
    return () => window.removeEventListener('message', onMessage)
  }, [])

  const clusterCount = stats?.cluster_count ?? 0
  const fileCount = stats?.file_count ?? 0

  return (
    <div style={{ width: '100%', height: '100%', position: 'relative', background: 'var(--bg-base)', overflow: 'hidden' }}>
      {/* Graph iframe */}
      {graphSrc ? (
        <iframe
          ref={iframeRef}
          src={graphSrc}
          onLoad={handleIframeLoad}
          style={{ width: '100%', height: '100%', border: 'none', display: 'block' }}
          title="LUMOS Knowledge Galaxy"
        />
      ) : (
        <div
          style={{
            width: '100%', height: '100%',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            flexDirection: 'column', gap: 16,
          }}
        >
          <motion.div
            animate={{ scale: [1, 1.05, 1], opacity: [0.4, 0.7, 0.4] }}
            transition={{ duration: 4, repeat: Infinity }}
            style={{
              width: 200, height: 200, borderRadius: '50%',
              border: '1px solid rgba(255,126,170,0.2)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
            }}
          >
            <motion.div
              animate={{ scale: [1, 1.08, 1] }}
              transition={{ duration: 3, repeat: Infinity, delay: 0.5 }}
              style={{
                width: 130, height: 130, borderRadius: '50%',
                border: '1px solid rgba(255,126,170,0.15)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
              }}
            >
              <div style={{ width: 60, height: 60, borderRadius: '50%', border: '1px solid rgba(255,126,170,0.3)' }} />
            </motion.div>
          </motion.div>
          <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>
            暂无星图 — 请先运行 LUMOS Pipeline 生成图谱
          </p>
          <button className="btn-secondary" style={{ fontSize: 12 }}>
            了解如何生成
          </button>
        </div>
      )}

      {/* Top Bar Overlay */}
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        style={{
          position: 'absolute', top: 16, left: 32, right: 32,
          display: 'flex', alignItems: 'center', gap: 16,
          zIndex: 50, pointerEvents: 'none',
        }}
      >
        <div
          className="liquid-glass-warm"
          style={{
            borderRadius: 9999,
            padding: '10px 20px',
            display: 'flex', alignItems: 'center', gap: 16,
            width: '100%', pointerEvents: 'auto',
          }}
        >
          {/* Left: back + title */}
          <button
            className="btn-secondary"
            style={{ fontSize: 12, padding: '4px 8px', display: 'flex', alignItems: 'center', gap: 6, flexShrink: 0 }}
            onClick={() => navigate('home')}
          >
            <ArrowLeft size={13} strokeWidth={1.5} />
            返回
          </button>

          <span className="heading-serif" style={{ fontSize: 16, flexShrink: 0 }}>知识星图</span>

          {/* Center: graph selector */}
          <div style={{ flex: 1, display: 'flex', justifyContent: 'center' }}>
            {graphFiles.length > 0 && (
              <div
                className="liquid-glass"
                style={{
                  borderRadius: 9999, padding: '6px 16px',
                  display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer',
                }}
              >
                <span className="mono-tag" style={{ fontSize: 11, color: 'var(--text-secondary)' }}>
                  {currentGraph ? formatGraphName(currentGraph) : '—'}
                </span>
                <ChevronDown size={11} color="var(--text-muted)" />
                <select
                  value={selectedGraph}
                  onChange={e => setSelectedGraph(Number(e.target.value))}
                  style={{
                    position: 'absolute', opacity: 0, cursor: 'pointer',
                    width: 200, height: 30,
                  }}
                >
                  {graphFiles.map((f, i) => (
                    <option key={i} value={i}>{formatGraphName(f)}</option>
                  ))}
                </select>
              </div>
            )}
          </div>

          {/* Right: Mode Tabs */}
          <div
            className="liquid-glass"
            style={{
              borderRadius: 9999, padding: '3px 4px',
              display: 'flex', alignItems: 'center', gap: 1,
              flexShrink: 0,
            }}
          >
            {MODE_TABS.map((tab) => (
              <button
                key={tab.key}
                onClick={() => sendMode(tab.key)}
                title={tab.short}
                style={{
                  padding: '5px 14px', borderRadius: 9999, fontSize: 11,
                  border: 'none', cursor: 'pointer',
                  transition: 'all 0.4s cubic-bezier(0.4,0,0.2,1)',
                  background: mode === tab.key
                    ? 'rgba(255,126,170,0.12)'
                    : 'transparent',
                  color: mode === tab.key
                    ? 'var(--accent-warm)'
                    : 'var(--text-muted)',
                  fontWeight: mode === tab.key ? 500 : 400,
                }}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Utility buttons */}
          <button
            className="btn-secondary"
            style={{ fontSize: 11, padding: '5px 10px', flexShrink: 0 }}
            title="全屏"
          >
            <Maximize2 size={12} />
          </button>
          <button
            className="btn-secondary"
            style={{ fontSize: 11, padding: '5px 10px', flexShrink: 0 }}
            title="导出"
          >
            <Download size={12} />
          </button>
        </div>
      </motion.div>

      {/* Bottom Bar — real stats */}
      {graphSrc && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5, duration: 0.4 }}
          style={{
            position: 'absolute', bottom: 20, left: '50%', transform: 'translateX(-50%)',
            zIndex: 40, pointerEvents: 'none',
          }}
        >
          <div
            className="liquid-glass"
            style={{
              borderRadius: 9999, padding: '7px 20px',
              display: 'flex', alignItems: 'center', gap: 4,
            }}
          >
            <span style={{ fontSize: 10, color: 'var(--text-muted)' }}>
              {fileCount} 碎片 · {clusterCount} 簇
            </span>
          </div>
        </motion.div>
      )}
    </div>
  )
}
