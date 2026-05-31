import { useMemo } from 'react'
import { GlassCard } from '../shared/GlassCard'
import { CalmSwitch } from './CalmSwitch'
import { DATA_PERMISSIONS, type PermissionKey } from './constants'

interface DataCollectionCardProps {
  permissions: Record<PermissionKey, boolean>
  onChange: (key: PermissionKey, value: boolean) => void
}

export function DataCollectionCard({ permissions, onChange }: DataCollectionCardProps) {
  const enabledCount = useMemo(
    () => Object.values(permissions).filter(Boolean).length,
    [permissions],
  )

  return (
    <GlassCard className="rights-card" style={{ borderRadius: 18, padding: '22px 24px', height: '100%' }}>
      <header className="rights-card__header">
        <h3 className="rights-card__title">数据采集授权</h3>
        <p className="rights-card__subtitle">控制 LUMOS 可从系统获取的信息范围</p>
      </header>

      <ul className="rights-permission-list">
        {DATA_PERMISSIONS.map(({ key, label, sub, icon: Icon }, i) => (
          <li
            key={key}
            className="rights-permission-row"
            style={{ borderTop: i === 0 ? 'none' : '1px solid var(--border-subtle)' }}
          >
            <Icon size={13} strokeWidth={1.5} color="var(--text-muted)" aria-hidden />
            <div className="rights-permission-row__text">
              <span className="rights-permission-row__label">{label}</span>
              <span className="rights-permission-row__sub">{sub}</span>
            </div>
            <CalmSwitch
              value={permissions[key]}
              onChange={v => onChange(key, v)}
              aria-label={label}
            />
          </li>
        ))}
      </ul>

      <p className="rights-card__footnote">
        已开启 {enabledCount}/6 项授权，可随时撤回，不影响本地数据
      </p>
    </GlassCard>
  )
}
