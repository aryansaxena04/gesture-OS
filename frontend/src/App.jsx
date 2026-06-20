import { useState, useEffect } from 'react'
import useWebSocket from './hooks/useWebSocket'
import CameraFeed from './components/CameraFeed'
import GestureDisplay from './components/GestureDisplay'
import FPSCounter from './components/FPSCounter'
import ActionLog from './components/ActionLog'
import ControlToggle from './components/ControlToggle'
import SettingsPanel from './components/SettingsPanel'
import HandModel3D from './components/HandModel3D'
import Toast from './components/Toast'

export default function App() {
  const { connected, data } = useWebSocket()
  const [controlOn, setControlOn] = useState(true)
  const [actionLog, setActionLog] = useState([])
  const [settings, setSettings] = useState({
    cooldown: 0.8,
    confidence: 0.7,
    smoothing: 0.6,
  })
  const [toastMsg, setToastMsg] = useState(null)

  useEffect(() => {
    if (data.gesture !== 'none' && data.confidence > 0) {
      setActionLog((prev) =>
        [
          {
            gesture: data.gesture_label,
            time: new Date().toLocaleTimeString(),
            confidence: data.confidence,
          },
          ...prev.slice(0, 49),
        ]
      )
    }
  }, [data.gesture, data.confidence, data.gesture_label])

  useEffect(() => {
    if (data.toast) {
      setToastMsg(data.toast)
      setTimeout(() => setToastMsg(null), 2000)
    }
  }, [data.toast])

  useEffect(() => {
    fetch(`http://${window.location.hostname}:8000/control/${controlOn ? 'on' : 'off'}`, { method: 'POST' })
  }, [controlOn])

  return (
    <div className="min-h-screen bg-slate-900 p-4 lg:p-6">
      <Toast message={toastMsg} />
      <header className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
            GestureOS
          </h1>
          <p className="text-slate-400 text-sm mt-1">AI Powered Hand Gesture Desktop Controller</p>
        </div>
        <span
          className={`px-3 py-1 rounded-full text-xs font-medium ${
            connected ? 'bg-emerald-500/20 text-emerald-400' : 'bg-red-500/20 text-red-400'
          }`}
        >
          {connected ? '● Connected' : '○ Disconnected'}
        </span>
      </header>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4 lg:gap-6">
        <div className="xl:col-span-2 space-y-4 lg:space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 lg:gap-6">
            <CameraFeed frame={data.frame} />
            <HandModel3D landmarks={data.landmarks} rotation={data.rotation} />
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <GestureDisplay gesture={data.gesture_label} confidence={data.confidence} />
            <FPSCounter fps={data.fps} />
            <ControlToggle on={controlOn} setOn={setControlOn} />
            <SettingsPanel settings={settings} setSettings={setSettings} />
          </div>
        </div>

        <div className="xl:col-span-1">
          <ActionLog log={actionLog} />
        </div>
      </div>
    </div>
  )
}
