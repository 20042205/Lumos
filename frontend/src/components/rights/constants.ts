import type { LucideIcon } from 'lucide-react'
import {
  Clipboard, Monitor, MapPin, Mic, Bell, Calendar,
  Feather, Scale, Mountain,
} from 'lucide-react'

export const CALM_EASE = [0.4, 0, 0.2, 1] as const
export const CALM_DURATION = 0.45

export type PermissionKey =
  | 'clipboard'
  | 'screenshot'
  | 'location'
  | 'microphone'
  | 'notifications'
  | 'calendar'

export const DATA_PERMISSIONS: {
  key: PermissionKey
  label: string
  sub: string
  icon: LucideIcon
}[] = [
  { key: 'clipboard',     label: '剪贴板内容', sub: '仅在主动归档时读取，不后台监听',     icon: Clipboard },
  { key: 'screenshot',    label: '屏幕截图',   sub: '用于知识碎片捕获，可随时关闭',       icon: Monitor },
  { key: 'location',      label: '地理位置',   sub: '用于情境关联，默认不记录精确坐标',   icon: MapPin },
  { key: 'microphone',    label: '麦克风',     sub: '仅语音输入时使用，不持续录音',       icon: Mic },
  { key: 'notifications', label: '通知权限',   sub: '控制 LUMOS 主动提醒的触达方式',     icon: Bell },
  { key: 'calendar',      label: '日历事件',   sub: '用于专注时段与会议边界推断',         icon: Calendar },
]

export type AgencyMode = 'light' | 'balanced' | 'deep'

export type AgencyFeature = { text: string; enabled: boolean }

export const AGENCY_OPTIONS: {
  key: AgencyMode
  label: string
  sub: string
  desc: string
  icon: LucideIcon
  features: AgencyFeature[]
}[] = [
  {
    key: 'light',
    label: 'Light',
    sub: '轻量',
    desc: '仅在你明确请求时介入，最大程度保留私域空间。',
    icon: Feather,
    features: [
      { text: '手动添加知识碎片', enabled: true },
      { text: '完全本地存储', enabled: true },
      { text: '被动关联提示', enabled: false },
      { text: '跨域灵感碰撞', enabled: false },
      { text: '主动推送摘要', enabled: false },
    ],
  },
  {
    key: 'balanced',
    label: 'Balanced',
    sub: '平衡',
    desc: '在你关注的领域主动提示关联，其余保持沉默。',
    icon: Scale,
    features: [
      { text: '手动添加知识碎片', enabled: true },
      { text: '完全本地存储', enabled: true },
      { text: '被动关联提示', enabled: true },
      { text: '跨域灵感碰撞', enabled: true },
      { text: '主动推送摘要', enabled: false },
    ],
  },
  {
    key: 'deep',
    label: 'Deep',
    sub: '深度',
    desc: '主动连接、推送、提醒，让 LUMOS 成为协同认知伙伴。',
    icon: Mountain,
    features: [
      { text: '手动添加知识碎片', enabled: true },
      { text: '完全本地存储', enabled: true },
      { text: '被动关联提示', enabled: true },
      { text: '跨域灵感碰撞', enabled: true },
      { text: '主动推送摘要', enabled: true },
    ],
  },
]

/** 0 = 关闭, 1–3 = 每天 N 次 */
export const PUSH_FREQ_LABELS = ['关闭', '每天 1 次', '每天 2 次', '每天 3 次'] as const

export const INITIAL_PERMISSIONS: Record<PermissionKey, boolean> = {
  clipboard: true,
  screenshot: false,
  location: false,
  microphone: true,
  notifications: false,
  calendar: false,
}

export const DEMO_STORAGE_STATS = {
  fragments: 247,
  clusters: 8,
  sizeMb: 12.4,
  syncedAgo: '3 分钟前',
}
