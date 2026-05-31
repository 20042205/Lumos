export interface FileEntry {
  file_index: number
  path: string
  name: string
  summary: string
}

export type WSMessageType = 'init' | 'click_ack'

export interface WSInitMessage {
  type: 'init'
  clicks: Record<string, number>
}

export interface WSClickAckMessage {
  type: 'click_ack'
  path: string
  click_count: number
  ring_count: number
}

export type WSMessage = WSInitMessage | WSClickAckMessage
