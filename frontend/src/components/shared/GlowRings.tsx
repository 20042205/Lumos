import { motion, AnimatePresence } from 'motion/react'

interface GlowRingsProps {
  count: number
  color?: string
  size?: number
  active?: boolean
}

export function GlowRings({ count, color = 'var(--lumos-sakura)', size = 60, active = false }: GlowRingsProps) {
  const rings = Array.from({ length: Math.min(count, 5) }, (_, i) => i)

  return (
    <div
      style={{
        position: 'relative',
        width: size,
        height: size,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexShrink: 0,
      }}
    >
      <AnimatePresence>
        {rings.map((i) => (
          <motion.div
            key={i}
            style={{
              position: 'absolute',
              borderRadius: '50%',
              border: `1px solid ${color}`,
              width: size + i * 14,
              height: size + i * 14,
              opacity: 0.4 - i * 0.07,
            }}
            initial={{ scale: 0.8, opacity: 0 }}
            animate={active
              ? {
                  scale: [1, 1.15, 1],
                  opacity: [0.4 - i * 0.07, 0.7 - i * 0.1, 0.4 - i * 0.07],
                }
              : { scale: 1, opacity: 0.4 - i * 0.07 }
            }
            transition={active
              ? { duration: 1.5, repeat: Infinity, delay: i * 0.15 }
              : { duration: 0.4, delay: i * 0.05 }
            }
          />
        ))}
      </AnimatePresence>
      {/* Center dot */}
      <div
        style={{
          width: 8,
          height: 8,
          borderRadius: '50%',
          background: color,
          boxShadow: `0 0 8px ${color}`,
        }}
      />
    </div>
  )
}
