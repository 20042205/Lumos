import { motion } from 'motion/react'
import { PUSH_FREQ_LABELS, CALM_DURATION, CALM_EASE } from './constants'

interface CalmSliderRowProps {
  label: string
  value: number
  onChange: (v: number) => void
  accent?: string
}

export function CalmSliderRow({ label, value, onChange, accent = 'var(--rights-slider)' }: CalmSliderRowProps) {
  const display = PUSH_FREQ_LABELS[value] ?? PUSH_FREQ_LABELS[0]
  const max = PUSH_FREQ_LABELS.length - 1

  return (
    <motion.div layout transition={{ duration: CALM_DURATION, ease: CALM_EASE }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
        <span style={{ fontSize: 12.5, color: 'var(--text-primary)', fontWeight: 400 }}>{label}</span>
        <motion.span
          key={display}
          initial={{ opacity: 0, y: 4 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: CALM_DURATION, ease: CALM_EASE }}
          className={`slider-value-pill${accent.includes('cool') ? ' slider-value-pill--cool' : ''}`}
          style={{ fontSize: 11, color: accent }}
        >
          {display}
        </motion.span>
      </div>
      <input
        type="range"
        min={0}
        max={max}
        step={1}
        value={value}
        onChange={e => onChange(Number(e.target.value))}
        className="calm-range"
        style={{ ['--range-accent' as string]: accent }}
        aria-valuemin={0}
        aria-valuemax={max}
        aria-valuenow={value}
        aria-label={label}
      />
      <motion.div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          marginTop: 8,
          padding: '0 2px',
        }}
      >
        {PUSH_FREQ_LABELS.map((tick, i) => (
          <span
            key={tick}
            style={{
              fontSize: 9.5,
              color: i === value ? accent : 'var(--text-muted)',
              opacity: i === value ? 1 : 0.65,
              transition: `color ${CALM_DURATION}s ease, opacity ${CALM_DURATION}s ease`,
              textAlign: 'center',
              flex: 1,
            }}
          >
            {tick}
          </span>
        ))}
      </motion.div>
    </motion.div>
  )
}
