import { useEffect, useRef, useState, useCallback } from 'react'

function getWsUrl() {
  const params = new URLSearchParams(window.location.search)
  const custom = params.get('backend')
  if (custom) {
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    return `${proto}//${custom}/ws/hand`
  }
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${proto}//${window.location.hostname}:8000/ws/hand`
}

export default function useWebSocket() {
  const ws = useRef(null)
  const [connected, setConnected] = useState(false)
  const [data, setData] = useState({
    gesture: 'none',
    gesture_label: 'No Gesture',
    confidence: 0,
    landmarks: [],
    rotation: { x: 0, y: 0, z: 0 },
    fps: 0,
    frame: '',
  })

  const connect = useCallback(() => {
    if (ws.current?.readyState === WebSocket.OPEN) return
    const url = getWsUrl()
    ws.current = new WebSocket(url)

    ws.current.onopen = () => setConnected(true)
    ws.current.onclose = () => {
      setConnected(false)
      setTimeout(connect, 3000)
    }
    ws.current.onerror = () => {
      ws.current?.close()
    }

    ws.current.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data)
        setData(parsed)
      } catch {}
    }
  }, [])

  useEffect(() => {
    connect()
    return () => ws.current?.close()
  }, [connect])

  const send = useCallback((msg) => {
    if (ws.current?.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(msg))
    }
  }, [])

  return { connected, data, send }
}
