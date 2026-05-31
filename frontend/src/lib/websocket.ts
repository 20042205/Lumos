import type { WSMessage } from '../types/api'

type Handler = (msg: WSMessage) => void

class WSManager {
  private ws: WebSocket | null = null
  private handlers = new Set<Handler>()
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null
  private url = ''
  private _connected = false
  private onConnectChange: ((v: boolean) => void) | null = null

  setOnConnectChange(fn: (v: boolean) => void) {
    this.onConnectChange = fn
  }

  connect(url: string) {
    this.url = url
    this._tryConnect()
  }

  private _tryConnect() {
    if (this.ws && this.ws.readyState <= WebSocket.OPEN) return
    try {
      this.ws = new WebSocket(this.url)
    } catch {
      this._scheduleReconnect()
      return
    }

    this.ws.onopen = () => {
      this._connected = true
      this.onConnectChange?.(true)
    }

    this.ws.onmessage = (e) => {
      try {
        const msg: WSMessage = JSON.parse(e.data)
        this.handlers.forEach(h => h(msg))
      } catch {
        // ignore
      }
    }

    this.ws.onclose = () => {
      this._connected = false
      this.onConnectChange?.(false)
      this._scheduleReconnect()
    }

    this.ws.onerror = () => {
      // onclose will fire after
    }
  }

  private _scheduleReconnect() {
    if (this.reconnectTimer) return
    this.reconnectTimer = setTimeout(() => {
      this.reconnectTimer = null
      this._tryConnect()
    }, 3000)
  }

  send(msg: object) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(msg))
    }
  }

  addHandler(fn: Handler): () => void {
    this.handlers.add(fn)
    return () => this.handlers.delete(fn)
  }

  get connected() {
    return this._connected
  }

  disconnect() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
    this.ws?.close()
    this.ws = null
  }
}

export const wsManager = new WSManager()
