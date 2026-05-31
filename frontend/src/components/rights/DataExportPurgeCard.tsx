import { useState } from 'react'
import { Download, Trash2 } from 'lucide-react'
import { GlassCard } from '../shared/GlassCard'
import { ConfirmDialog } from './ConfirmDialog'
import { DEMO_STORAGE_STATS } from './constants'

interface DataExportPurgeCardProps {
  onExport: () => void
  onPurgeConfirm: () => void
}

export function DataExportPurgeCard({ onExport, onPurgeConfirm }: DataExportPurgeCardProps) {
  const [confirmOpen, setConfirmOpen] = useState(false)
  const { fragments, clusters, sizeMb, syncedAgo } = DEMO_STORAGE_STATS

  return (
    <>
      <GlassCard className="rights-card" style={{ borderRadius: 18, padding: '22px 24px', height: '100%' }}>
        <header className="rights-card__header">
          <h3 className="rights-card__title">数据导出与清除</h3>
          <p className="rights-card__subtitle">本地知识库状态与数据主权操作</p>
        </header>

        <p className="rights-storage-status mono-tag">
          <span>{fragments} 碎片</span>
          <span className="rights-storage-status__sep">|</span>
          <span>{clusters} 簇</span>
          <span className="rights-storage-status__sep">|</span>
          <span>{sizeMb} MB 占用</span>
          <span className="rights-storage-status__sep">|</span>
          <span>{syncedAgo} 同步</span>
        </p>

        <div className="rights-export-actions">
          <button
            type="button"
            className="btn-primary"
            onClick={onExport}
            style={{
              flex: 1,
              justifyContent: 'center',
              fontSize: 12,
              padding: '10px 16px',
            }}
          >
            <Download size={13} strokeWidth={1.6} />
            一键导出 JSON
          </button>
          <button
            type="button"
            className="btn-danger-calm"
            onClick={() => setConfirmOpen(true)}
            style={{ flex: 1 }}
          >
            <Trash2 size={13} strokeWidth={1.6} />
            清除所有本地数据
          </button>
        </div>
      </GlassCard>

      <ConfirmDialog
        open={confirmOpen}
        title="清除所有本地数据？"
        message="此操作将删除本机全部碎片、簇与索引。演示模式下不会真正删除文件。确认前请确保已导出备份。"
        confirmLabel="确认清除"
        onCancel={() => setConfirmOpen(false)}
        onConfirm={() => {
          setConfirmOpen(false)
          onPurgeConfirm()
        }}
      />
    </>
  )
}
