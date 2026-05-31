import { motion } from 'motion/react'
import { GlassCard } from '../shared/GlassCard'
import { AGENCY_OPTIONS, type AgencyMode, CALM_DURATION, CALM_EASE } from './constants'

interface AgenticLevelsCardProps {
  value: AgencyMode
  onChange: (mode: AgencyMode) => void
}

export function AgenticLevelsCard({ value, onChange }: AgenticLevelsCardProps) {
  return (
    <GlassCard className="rights-card" style={{ borderRadius: 18, padding: '22px 24px', height: '100%' }}>
      <header className="rights-card__header">
        <h3 className="rights-card__title">Agentic Sensation Levels</h3>
        <p className="rights-card__subtitle">感知深度 · 决定 LUMOS 主动介入你认知的边界</p>
      </header>

      <div className="rights-agency-list">
        {AGENCY_OPTIONS.map(({ key, label, sub, desc, icon: Icon, features }) => {
          const active = value === key
          return (
            <motion.button
              key={key}
              type="button"
              onClick={() => onChange(key)}
              whileTap={{ scale: 0.99 }}
              className={`radio-card${active ? ' radio-card--active' : ''}`}
              aria-pressed={active}
              transition={{ duration: CALM_DURATION, ease: CALM_EASE }}
            >
              <div className="radio-card__head">
                <Icon
                  size={14}
                  strokeWidth={1.5}
                  color={active ? 'var(--rights-active)' : 'var(--text-muted)'}
                />
                <span
                  className="radio-card__label"
                  style={{ color: active ? undefined : 'var(--text-primary)' }}
                >
                  {label}
                </span>
                <span className="radio-card__sub">{sub}</span>
                {active && (
                  <motion.span
                    layoutId="agency-selected-dot"
                    className="radio-card__dot"
                    transition={{ type: 'tween', duration: CALM_DURATION, ease: CALM_EASE }}
                  />
                )}
              </div>
              <p className="radio-card__desc">{desc}</p>
              <ul className="rights-agency-features rights-agency-features--inline">
                {features.map(({ text, enabled }) => (
                  <li
                    key={text}
                    className="rights-agency-features__item"
                    style={{
                      color: enabled ? 'var(--text-secondary)' : 'var(--text-muted)',
                      opacity: enabled ? (active ? 1 : 0.7) : 0.4,
                    }}
                  >
                    {text}
                  </li>
                ))}
              </ul>
            </motion.button>
          )
        })}
      </div>
    </GlassCard>
  )
}
