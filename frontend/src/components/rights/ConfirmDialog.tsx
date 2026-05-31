import { motion, AnimatePresence } from 'motion/react'
import { GlassCard } from '../shared/GlassCard'
import { CALM_DURATION, CALM_EASE } from './constants'

interface ConfirmDialogProps {
  open: boolean
  title: string
  message: string
  confirmLabel?: string
  cancelLabel?: string
  onConfirm: () => void
  onCancel: () => void
}

export function ConfirmDialog({
  open,
  title,
  message,
  confirmLabel = '确认清除',
  cancelLabel = '取消',
  onConfirm,
  onCancel,
}: ConfirmDialogProps) {
  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: CALM_DURATION, ease: CALM_EASE }}
          style={{
            position: 'fixed',
            inset: 0,
            zIndex: 300,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'rgba(0,0,0,0.48)',
            padding: 24,
          }}
          onClick={onCancel}
        >
          <motion.div
            initial={{ opacity: 0, y: 12, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.98 }}
            transition={{ duration: CALM_DURATION, ease: CALM_EASE }}
            onClick={e => e.stopPropagation()}
            style={{ maxWidth: 400, width: '100%' }}
          >
            <GlassCard style={{ borderRadius: 18, padding: '24px 28px' }}>
              <h3 style={{ fontSize: 15, color: 'var(--text-primary)', fontWeight: 400, marginBottom: 10 }}>
                {title}
              </h3>
              <p style={{ fontSize: 12, color: 'var(--text-muted)', lineHeight: 1.65, marginBottom: 22 }}>
                {message}
              </p>
              <motion.div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end' }}>
                <button type="button" className="btn-secondary" onClick={onCancel} style={{ fontSize: 12, padding: '8px 18px' }}>
                  {cancelLabel}
                </button>
                <button type="button" className="btn-danger-calm" onClick={onConfirm}>
                  {confirmLabel}
                </button>
              </motion.div>
            </GlassCard>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
