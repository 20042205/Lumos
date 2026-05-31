import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'motion/react'
import { Search, Grid, List, SortAsc, X, Wand2, ExternalLink } from 'lucide-react'
import { FileTypeIcon } from '../components/shared/FileTypeIcon'
import { GlowRings } from '../components/shared/GlowRings'
import { useFilesStore } from '../store/filesStore'
import { useWsStore } from '../store/wsStore'
import { openFile } from '../lib/api'
import { wsManager } from '../lib/websocket'
import { fileName, fileExtension, hashColor, glowOpacity } from '../lib/utils'

const FILTER_TYPES = ['全部', 'PDF', '图片', '文本', '代码', '链接']

export function FileLibrary() {
  const files = useFilesStore(s => s.files)
  const clickCounts = useWsStore(s => s.clickCounts)
  const ringCounts = useWsStore(s => s.ringCounts)
  const [query, setQuery] = useState('')
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid')
  const [activeFilter, setActiveFilter] = useState('全部')
  const [dragOver, setDragOver] = useState(false)
  const [selectedFile, setSelectedFile] = useState<number | null>(null)

  const filtered = files.filter(f => {
    const matchQuery = !query || f.name.toLowerCase().includes(query.toLowerCase())
    return matchQuery
  })

  const handleClick = useCallback(async (path: string) => {
    wsManager.send({ type: 'click', path })
    try { await openFile(path) } catch {}
  }, [])

  const selected = selectedFile !== null ? files[selectedFile] : null

  return (
    <div
      style={{ height: '100%', display: 'flex', flexDirection: 'column', background: 'var(--bg-base)', overflow: 'hidden' }}
      onDragOver={e => { e.preventDefault(); setDragOver(true) }}
      onDragLeave={() => setDragOver(false)}
      onDrop={e => { e.preventDefault(); setDragOver(false) }}
    >
      {/* Drag overlay */}
      <AnimatePresence>
        {dragOver && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            style={{
              position: 'absolute', inset: 0, zIndex: 100,
              background: 'rgba(18,16,14,0.8)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              flexDirection: 'column', gap: 16,
              border: '2px dashed var(--accent-warm)',
              borderRadius: 0,
            }}
          >
            <motion.div animate={{ scale: [1, 1.1, 1] }} transition={{ duration: 1.5, repeat: Infinity }}>
              <Wand2 size={40} color="var(--accent-warm)" strokeWidth={1} />
            </motion.div>
            <p style={{ color: 'var(--text-primary)', fontSize: 18 }}>松开以交给 LUMOS</p>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Top Bar */}
      <div style={{ padding: '24px 32px 0', flexShrink: 0 }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <h1 className="heading-serif" style={{ fontSize: 28 }}>文件库</h1>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            {/* Search */}
            <div
              className="liquid-glass"
              style={{
                borderRadius: 9999, padding: '8px 16px',
                display: 'flex', alignItems: 'center', gap: 8, width: 280,
              }}
            >
              <Search size={13} color="var(--text-muted)" strokeWidth={1.5} />
              <input
                value={query}
                onChange={e => setQuery(e.target.value)}
                placeholder="搜索文件…"
                style={{
                  background: 'transparent', border: 'none', outline: 'none',
                  fontSize: 12, color: 'var(--text-primary)', flex: 1,
                  fontFamily: 'Barlow', fontWeight: 300,
                }}
              />
            </div>
            {/* View toggle */}
            <div className="liquid-glass" style={{ borderRadius: 8, padding: '4px', display: 'flex' }}>
              {(['grid', 'list'] as const).map(v => (
                <button
                  key={v}
                  onClick={() => setViewMode(v)}
                  style={{
                    padding: '5px 8px', borderRadius: 6, border: 'none', cursor: 'pointer',
                    background: viewMode === v ? 'rgba(255,126,170,0.2)' : 'transparent',
                    color: viewMode === v ? 'var(--accent-warm)' : 'var(--text-muted)',
                    display: 'flex', alignItems: 'center',
                  }}
                >
                  {v === 'grid' ? <Grid size={13} /> : <List size={13} />}
                </button>
              ))}
            </div>
            <button className="btn-secondary" style={{ fontSize: 11, display: 'flex', alignItems: 'center', gap: 5 }}>
              <SortAsc size={12} /> 排序
            </button>
          </div>
        </div>

        {/* Filters */}
        <div style={{ display: 'flex', gap: 8, marginTop: 16, marginBottom: 20 }}>
          {FILTER_TYPES.map(f => (
            <button
              key={f}
              onClick={() => setActiveFilter(f)}
              className={`badge ${activeFilter === f ? 'badge-warm' : ''}`}
              style={{
                cursor: 'pointer', border: 'none',
                background: activeFilter === f ? 'rgba(255,126,170,0.1)' : 'rgba(232,236,245,0.04)',
                color: activeFilter === f ? 'var(--accent-warm)' : 'var(--text-muted)',
                fontSize: 11,
              }}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {/* File Grid/List */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '0 32px 32px' }}>
        {files.length === 0 ? (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: 300, flexDirection: 'column', gap: 16 }}>
            <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>暂无文件 — 运行 LUMOS Pipeline 后文件将出现在这里</p>
          </div>
        ) : viewMode === 'grid' ? (
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
              gap: 16,
            }}
          >
            {filtered.map((f, i) => {
              const rings = ringCounts[f.path] ?? 0
              const clicks = clickCounts[f.path] ?? 0
              const color = hashColor(f.name)
              const ext = fileExtension(f.path)
              const glow = glowOpacity(clicks)

              return (
                <motion.div
                  key={f.file_index}
                  initial={{ opacity: 0, y: 8, scale: 0.97 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  transition={{ delay: i * 0.02 }}
                  className="liquid-glass"
                  style={{
                    borderRadius: 16, overflow: 'hidden', cursor: 'pointer',
                    boxShadow: clicks > 0 ? `0 0 ${glow * 60}px rgba(255,126,170,${glow * 0.4})` : undefined,
                    transition: 'all 300ms ease',
                    position: 'relative',
                  }}
                  whileHover={{ y: -2, boxShadow: `0 8px 32px rgba(0,0,0,0.3), 0 0 20px rgba(255,126,170,0.15)` }}
                  onClick={() => {
                    setSelectedFile(i)
                    handleClick(f.path)
                  }}
                >
                  {/* Left brightness edge */}
                  <div
                    style={{
                      position: 'absolute', left: 0, top: 0, bottom: 0, width: 2,
                      background: color,
                      opacity: Math.max(0.1, glow),
                    }}
                  />

                  {/* Top color zone */}
                  <div
                    style={{
                      height: 90, background: `linear-gradient(135deg, ${color}18 0%, ${color}08 100%)`,
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                    }}
                  >
                    <FileTypeIcon path={f.path} size={28} color={color} />
                  </div>

                  {/* Content */}
                  <div style={{ padding: '10px 14px 14px' }}>
                    <div
                      className="mono-tag"
                      style={{
                        fontSize: 12, color: 'var(--text-primary)', fontWeight: 400,
                        overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
                        marginBottom: 4,
                      }}
                    >
                      {f.name}
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <span className="badge" style={{ fontSize: 9, padding: '2px 7px', background: `${color}15`, color, border: `1px solid ${color}33` }}>
                        {ext.toUpperCase()}
                      </span>
                      {rings > 0 && (
                        <div style={{ transform: 'scale(0.55)', transformOrigin: 'right center' }}>
                          <GlowRings count={rings} color={color} size={24} />
                        </div>
                      )}
                    </div>
                  </div>
                </motion.div>
              )
            })}
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {filtered.map((f, i) => {
              const rings = ringCounts[f.path] ?? 0
              const clicks = clickCounts[f.path] ?? 0
              const color = hashColor(f.name)

              return (
                <motion.div
                  key={f.file_index}
                  initial={{ opacity: 0, x: -8 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.015 }}
                  className="liquid-glass"
                  style={{
                    borderRadius: 12, padding: '12px 16px',
                    display: 'flex', alignItems: 'center', gap: 14, cursor: 'pointer',
                  }}
                  whileHover={{ x: 2 }}
                  onClick={() => {
                    setSelectedFile(i)
                    handleClick(f.path)
                  }}
                >
                  <div style={{ width: 3, height: 36, borderRadius: 2, background: color, opacity: 0.4, flexShrink: 0 }} />
                  <FileTypeIcon path={f.path} size={16} color={color} />
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div className="mono-tag" style={{ fontSize: 12, color: 'var(--text-primary)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {fileName(f.path)}
                    </div>
                    <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 2, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {f.summary?.slice(0, 60)}…
                    </div>
                  </div>
                  {rings > 0 && (
                    <div style={{ transform: 'scale(0.6)', transformOrigin: 'right center', flexShrink: 0 }}>
                      <GlowRings count={rings} color={color} size={20} />
                    </div>
                  )}
                  <span style={{ fontSize: 10, color: 'var(--text-muted)', flexShrink: 0 }}>
                    {clicks > 0 ? `${clicks}次` : '未访问'}
                  </span>
                </motion.div>
              )
            })}
          </div>
        )}
      </div>

      {/* Right Panel: File Detail */}
      <AnimatePresence>
        {selected && (
          <motion.div
            initial={{ x: 320, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: 320, opacity: 0 }}
            transition={{ type: 'spring', damping: 25, stiffness: 200 }}
            style={{
              position: 'absolute', right: 0, top: 0, bottom: 0, width: 320,
              background: 'var(--bg-surface)', borderLeft: '1px solid var(--border-subtle)',
              padding: 24, zIndex: 20, overflowY: 'auto',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 20 }}>
              <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>文件详情</span>
              <button
                onClick={() => setSelectedFile(null)}
                style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}
              >
                <X size={16} />
              </button>
            </div>

            <div style={{ display: 'flex', gap: 10, marginBottom: 16 }}>
              <FileTypeIcon path={selected.path} size={20} color={hashColor(selected.name)} />
              <div>
                <div className="mono-tag" style={{ fontSize: 13, color: 'var(--text-primary)' }}>{selected.name}</div>
                <div style={{ fontSize: 10, color: 'var(--text-muted)', marginTop: 3, wordBreak: 'break-all' }}>{selected.path}</div>
              </div>
            </div>

            <div className="divider" style={{ marginBottom: 16 }} />

            <p style={{ fontSize: 12, color: 'var(--text-secondary)', lineHeight: 1.7 }}>
              {selected.summary || '暂无摘要'}
            </p>

            <div style={{ marginTop: 20 }}>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 8 }}>访问次数</div>
              <div style={{ fontSize: 24, color: 'var(--accent-warm)', fontFamily: 'Instrument Serif', fontStyle: 'italic' }}>
                {clickCounts[selected.path] ?? 0}
              </div>
            </div>

            <button
              className="btn-primary"
              style={{ marginTop: 24, width: '100%', justifyContent: 'center', gap: 8 }}
              onClick={() => handleClick(selected.path)}
            >
              <ExternalLink size={13} /> 打开文件
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
