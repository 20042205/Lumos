import { useEffect, useRef } from 'react'
import type { FileEntry } from '../../types/api'
import { hashColor } from '../../lib/utils'
import { useWsStore } from '../../store/wsStore'

interface MiniConstellationProps {
  files: FileEntry[]
  width?: number
  height?: number
}

interface Node {
  x: number
  y: number
  r: number
  color: string
  label: string
  glow: number
}

export function MiniConstellation({ files, width = 600, height = 240 }: MiniConstellationProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const clickCounts = useWsStore(s => s.clickCounts)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    // Set device pixel ratio
    const dpr = window.devicePixelRatio || 1
    canvas.width = width * dpr
    canvas.height = height * dpr
    canvas.style.width = width + 'px'
    canvas.style.height = height + 'px'
    ctx.scale(dpr, dpr)

    // Clear
    ctx.clearRect(0, 0, width, height)

    if (files.length === 0) return

    // Seed deterministic positions using file name hash
    const nodes: Node[] = files.map((f, i) => {
      const angle = (i / files.length) * Math.PI * 2
      const radius = 0.3 + ((i * 137 + 50) % 100) / 200 // 0.3–0.8 of half-size
      const cx = width / 2 + Math.cos(angle) * radius * (width * 0.38)
      const cy = height / 2 + Math.sin(angle) * radius * (height * 0.38)
      const clicks = clickCounts[f.path] ?? 0
      return {
        x: cx,
        y: cy,
        r: 3 + Math.min(clicks * 0.4, 4),
        color: hashColor(f.name),
        label: f.name.slice(0, 12),
        glow: Math.min(clicks * 0.15, 0.8),
      }
    })

    // Draw edges (thin, low opacity)
    ctx.globalAlpha = 0.08
    ctx.strokeStyle = '#E8ECF5'
    ctx.lineWidth = 0.5
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const dx = nodes[i].x - nodes[j].x
        const dy = nodes[i].y - nodes[j].y
        const dist = Math.sqrt(dx * dx + dy * dy)
        if (dist < width * 0.22) {
          ctx.beginPath()
          ctx.moveTo(nodes[i].x, nodes[i].y)
          ctx.lineTo(nodes[j].x, nodes[j].y)
          ctx.stroke()
        }
      }
    }

    // Draw nodes
    nodes.forEach((n) => {
      // Glow
      if (n.glow > 0) {
        const grad = ctx.createRadialGradient(n.x, n.y, 0, n.x, n.y, n.r * 6)
        grad.addColorStop(0, n.color + Math.round(n.glow * 255).toString(16).padStart(2, '0'))
        grad.addColorStop(1, 'transparent')
        ctx.globalAlpha = n.glow
        ctx.fillStyle = grad
        ctx.beginPath()
        ctx.arc(n.x, n.y, n.r * 6, 0, Math.PI * 2)
        ctx.fill()
      }

      // Dot
      ctx.globalAlpha = 0.75
      ctx.fillStyle = n.color
      ctx.beginPath()
      ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2)
      ctx.fill()
    })

    ctx.globalAlpha = 1
  }, [files, clickCounts, width, height])

  return (
    <canvas
      ref={canvasRef}
      style={{
        width,
        height,
        borderRadius: 12,
        display: 'block',
      }}
    />
  )
}
