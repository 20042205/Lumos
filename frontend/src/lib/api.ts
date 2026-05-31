import type { FileEntry } from '../types/api'

export async function fetchFiles(): Promise<FileEntry[]> {
  const res = await fetch('/api/files')
  if (!res.ok) throw new Error('Failed to fetch files')
  return res.json()
}

export async function fetchGraphs(): Promise<string[]> {
  const res = await fetch('/api/graphs')
  if (!res.ok) throw new Error('Failed to fetch graphs')
  return res.json()
}

export async function fetchStats(): Promise<{ file_count: number; cluster_count: number; graph_count: number }> {
  const res = await fetch('/api/stats')
  if (!res.ok) throw new Error('Failed to fetch stats')
  return res.json()
}

export async function openFile(path: string): Promise<void> {
  await fetch('/open', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ path }),
  })
}
