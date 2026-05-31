import { motion } from 'motion/react'
import { CALM_DURATION, CALM_EASE } from './constants'

interface CalmSwitchProps {
  value: boolean
  onChange: (v: boolean) => void
  'aria-label'?: string
}

export function CalmSwitch({ value, onChange, 'aria-label': ariaLabel }: CalmSwitchProps) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={value}
      aria-label={ariaLabel}
      onClick={() => onChange(!value)}
      className={`calm-switch${value ? ' calm-switch--on' : ''}`}
    >
      <motion.span
        layout
        className="calm-switch__thumb"
        transition={{ type: 'tween', duration: CALM_DURATION, ease: CALM_EASE }}
        style={{ left: value ? 21 : 3 }}
      />
    </button>
  )
}
