import { useEffect } from 'react'
import { fetchFiles, fetchGraphs, fetchStats } from '../lib/api'
import { useFilesStore } from '../store/filesStore'

export function useFileIndex() {
  const { setFiles, setGraphFiles, setStats, setLoading, setError } = useFilesStore()

  useEffect(() => {
    setLoading(true)
    Promise.all([fetchFiles(), fetchGraphs(), fetchStats()])
      .then(([files, graphs, stats]) => {
        setFiles(files)
        setGraphFiles(graphs)
        setStats(stats)
        setError(null)
      })
      .catch((e) => {
        setError(e.message)
      })
      .finally(() => setLoading(false))
  }, [])
}
