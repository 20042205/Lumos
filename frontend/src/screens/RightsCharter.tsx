import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'motion/react'
import { Check } from 'lucide-react'
import { FadeUp } from '../components/shared/FadeUp'
import { DataCollectionCard } from '../components/rights/DataCollectionCard'
import { AgenticLevelsCard } from '../components/rights/AgenticLevelsCard'
import { DataExportPurgeCard } from '../components/rights/DataExportPurgeCard'
import { PushFrequencyCard } from '../components/rights/PushFrequencyCard'
import {
  INITIAL_PERMISSIONS,
  type PermissionKey,
  type AgencyMode,
  CALM_DURATION,
  CALM_EASE,
} from '../components/rights/constants'

function Toast({ message, show }: { message: string; show: boolean }) {
  return (
    <AnimatePresence>
      {show && (
        <motion.div
          className="rights-toast"
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -8 }}
          transition={{ duration: CALM_DURATION, ease: CALM_EASE }}
          style={{ position: 'fixed', top: 28, right: 32, zIndex: 200 }}
        >
          <Check size={13} strokeWidth={2} />
          {message}
        </motion.div>
      )}
    </AnimatePresence>
  )
}

const INITIAL_AGENCY: AgencyMode = 'balanced'

export function RightsCharter() {
  const [permissions, setPermissions] = useState(INITIAL_PERMISSIONS)
  const [agency, setAgency] = useState<AgencyMode>(INITIAL_AGENCY)
  const [dailyDigest, setDailyDigest] = useState(2)
  const [associationAlert, setAssociationAlert] = useState(1)
  const [toast, setToast] = useState({ msg: '', show: false })

  const showToast = useCallback((msg: string) => {
    setToast({ msg, show: true })
    setTimeout(() => setToast(t => ({ ...t, show: false })), 1600)
  }, [])

  const handlePermissionChange = (key: PermissionKey, value: boolean) => {
    setPermissions(p => ({ ...p, [key]: value }))
  }

  const handleReset = () => {
    setPermissions(INITIAL_PERMISSIONS)
    setAgency(INITIAL_AGENCY)
    setDailyDigest(2)
    setAssociationAlert(1)
    showToast('已恢复默认')
  }

  return (
    <div className="rights-page">
      <Toast message={toast.msg} show={toast.show} />

      <div className="rights-page__inner">
        <FadeUp>
          <header className="rights-page__header">
            <div>
              <h1 className="heading-serif rights-page__title">权利清单</h1>
              <p className="rights-page__intro">
                宁静认知系统的控制中枢：你的数据如何被采集、被感知、被导出、被触达，均由你定义。
              </p>
            </div>
            <div className="rights-page__actions">
              <button type="button" className="btn-secondary" onClick={handleReset} style={{ fontSize: 11.5, padding: '7px 16px' }}>
                重置默认
              </button>
              <button
                type="button"
                className="btn-primary"
                onClick={() => showToast('设置已保存')}
                style={{ fontSize: 11.5, padding: '7px 18px' }}
              >
                <Check size={12} strokeWidth={2} />
                保存设置
              </button>
            </div>
          </header>
        </FadeUp>

        <motion.div
          className="rights-grid"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: CALM_DURATION, delay: 0.08, ease: CALM_EASE }}
        >
          <FadeUp delay={0.1}>
            <DataCollectionCard permissions={permissions} onChange={handlePermissionChange} />
          </FadeUp>
          <FadeUp delay={0.15}>
            <AgenticLevelsCard value={agency} onChange={setAgency} />
          </FadeUp>
          <FadeUp delay={0.2}>
            <DataExportPurgeCard
              onExport={() => showToast('导出已开始（演示）')}
              onPurgeConfirm={() => showToast('已清除（演示）')}
            />
          </FadeUp>
          <FadeUp delay={0.25}>
            <PushFrequencyCard
              dailyDigest={dailyDigest}
              associationAlert={associationAlert}
              onDailyDigestChange={setDailyDigest}
              onAssociationAlertChange={setAssociationAlert}
            />
          </FadeUp>
        </motion.div>

        <FadeUp delay={0.35}>
          <p className="rights-page__footer">
            权利清单遵循 LUMOS 数字尊严协议 v1.0 · 修改将仅作用于本地实例
          </p>
        </FadeUp>
      </div>
    </div>
  )
}
