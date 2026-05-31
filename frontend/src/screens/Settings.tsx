import { ScrollText } from 'lucide-react'
import { FadeUp } from '../components/shared/FadeUp'
import { GlassCard } from '../components/shared/GlassCard'
import { useUIStore } from '../store/uiStore'

export function Settings() {
  const navigate = useUIStore(s => s.navigate)

  return (
    <div className="settings-placeholder">
      <FadeUp>
        <GlassCard style={{ borderRadius: 20, padding: '40px 36px' }}>
          <div className="settings-placeholder__inner">
            <h1 className="heading-serif settings-placeholder__title">归档设置已迁移</h1>
            <p className="settings-placeholder__text">
              数据采集、感知深度、导出与推送等控制台能力已整合至「权利清单」。请从左侧设置菜单进入权利清单继续配置。
            </p>
            <button
              type="button"
              className="btn-primary"
              onClick={() => navigate('rights')}
              style={{ margin: '0 auto', display: 'inline-flex' }}
            >
              <ScrollText size={14} strokeWidth={1.5} />
              前往权利清单
            </button>
          </div>
        </GlassCard>
      </FadeUp>
    </div>
  )
}
