import { GlassCard } from '../shared/GlassCard'
import { CalmSliderRow } from './CalmSliderRow'

interface PushFrequencyCardProps {
  dailyDigest: number
  associationAlert: number
  onDailyDigestChange: (v: number) => void
  onAssociationAlertChange: (v: number) => void
}

export function PushFrequencyCard({
  dailyDigest,
  associationAlert,
  onDailyDigestChange,
  onAssociationAlertChange,
}: PushFrequencyCardProps) {
  return (
    <GlassCard
      variant="cool"
      className="rights-card"
      style={{ borderRadius: 18, padding: '22px 24px', height: '100%' }}
    >
      <header className="rights-card__header">
        <h3 className="rights-card__title">推送频率自定义</h3>
        <p className="rights-card__subtitle">以克制节奏触达，避免注意力侵扰</p>
      </header>

      <div className="rights-slider-stack">
        <CalmSliderRow
          label="每日知识摘要"
          value={dailyDigest}
          onChange={onDailyDigestChange}
          accent="var(--rights-slider)"
        />
        <CalmSliderRow
          label="关联发现提醒"
          value={associationAlert}
          onChange={onAssociationAlertChange}
          accent="var(--accent-cool)"
        />
      </div>
    </GlassCard>
  )
}
