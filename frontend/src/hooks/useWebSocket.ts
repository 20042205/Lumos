import { useEffect } from 'react'
import { wsManager } from '../lib/websocket'
import { useWsStore } from '../store/wsStore'

export function useWebSocket() {
  const { setConnected, initCounts, updateCount } = useWsStore()

  useEffect(() => {
    wsManager.setOnConnectChange(setConnected)

    const unsub = wsManager.addHandler((msg) => {
      if (msg.type === 'init') {
        initCounts(msg.clicks)
      } else if (msg.type === 'click_ack') {
        updateCount(msg.path, msg.click_count, msg.ring_count)
      }
    })

    wsManager.connect('ws://localhost:8000/ws')

    return () => {
      unsub()
    }
  }, [])
}
