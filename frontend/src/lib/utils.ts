export function ringCount(clicks: number): number {
  if (clicks === 0) return 0
  if (clicks < 3) return 1
  if (clicks < 8) return 2
  if (clicks < 20) return 3
  if (clicks < 50) return 4
  return 5
}

export function glowOpacity(clicks: number): number {
  if (clicks === 0) return 0.06
  if (clicks < 3) return 0.12
  if (clicks < 10) return 0.22
  if (clicks < 30) return 0.35
  return 0.5
}

export function fileExtension(path: string): string {
  const parts = path.split('.')
  return parts.length > 1 ? parts[parts.length - 1].toLowerCase() : 'file'
}

export function fileName(path: string): string {
  return path.split('/').pop() ?? path
}

export function hashColor(str: string): string {
  const colors = [
    '#FF7EAA', '#7D97F4', '#B7F5C2',
    '#9BA8F0', '#FFB3CC', '#A8E8B8',
    '#C4D4FF', '#FF9EC4', '#D4F5DC',
  ]
  let h = 0
  for (let i = 0; i < str.length; i++) h = (h * 31 + str.charCodeAt(i)) >>> 0
  return colors[h % colors.length]
}

export function formatDate(iso: string): string {
  const d = new Date(iso)
  return `${d.getMonth() + 1}/${d.getDate()}`
}

export function timeOfDayGreeting(): string {
  const h = new Date().getHours()
  if (h < 5) return '深夜好'
  if (h < 9) return '早上好'
  if (h < 12) return '上午好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  if (h < 22) return '晚上好'
  return '夜深了'
}
