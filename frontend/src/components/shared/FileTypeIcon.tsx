import {
  FileText, Image, Code2, Music, FileBox, Link, BookOpen,
  FileSpreadsheet, Video, File,
} from 'lucide-react'

interface FileTypeIconProps {
  path: string
  size?: number
  color?: string
}

function getIcon(ext: string) {
  switch (ext) {
    case 'txt': case 'md': case 'doc': case 'docx': return FileText
    case 'jpg': case 'jpeg': case 'png': case 'gif': case 'webp': case 'svg': return Image
    case 'py': case 'ts': case 'tsx': case 'js': case 'jsx': case 'json': return Code2
    case 'mp3': case 'wav': case 'flac': case 'm4a': return Music
    case 'mp4': case 'mov': case 'avi': return Video
    case 'pdf': return BookOpen
    case 'ino': return Code2
    case 'xls': case 'xlsx': case 'csv': return FileSpreadsheet
    case 'zip': case 'tar': case 'gz': return FileBox
    case 'url': case 'webloc': return Link
    default: return File
  }
}

export function FileTypeIcon({ path, size = 16, color = 'var(--text-secondary)' }: FileTypeIconProps) {
  const isUrl = path.startsWith('http://') || path.startsWith('https://')
  const ext = isUrl ? 'url' : (path.split('.').pop()?.toLowerCase() ?? '')
  const Icon = getIcon(ext)
  return <Icon size={size} color={color} strokeWidth={1.5} />
}
