import type { ReactNode, CSSProperties } from 'react'
import type { GlassVariant } from '../../types/ui'

interface GlassCardProps {
  children: ReactNode
  variant?: GlassVariant
  className?: string
  style?: CSSProperties
  onClick?: () => void
}

const variantClass: Record<GlassVariant, string> = {
  default: 'liquid-glass',
  warm: 'liquid-glass-warm',
  cool: 'liquid-glass-cool',
  creator: 'liquid-glass-creator',
}

export function GlassCard({ children, variant = 'default', className = '', style, onClick }: GlassCardProps) {
  return (
    <div
      className={`${variantClass[variant]} ${className}`}
      style={style}
      onClick={onClick}
    >
      {children}
    </div>
  )
}
