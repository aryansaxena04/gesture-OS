export default function SettingsPanel({ settings, setSettings }) {
  const update = (key, val) => setSettings((s) => ({ ...s, [key]: parseFloat(val) }))
  return (
    <div className="glass rounded-xl p-3 glow">
      <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
        Settings
      </h2>
      <div className="space-y-3">
        <div>
          <label className="text-[10px] text-slate-500 flex justify-between">
            <span>Cooldown</span>
            <span className="text-slate-400">{settings.cooldown.toFixed(1)}s</span>
          </label>
          <input
            type="range"
            min="0.2"
            max="2"
            step="0.1"
            value={settings.cooldown}
            onChange={(e) => update('cooldown', e.target.value)}
            className="w-full accent-cyan-500"
          />
        </div>
        <div>
          <label className="text-[10px] text-slate-500 flex justify-between">
            <span>Confidence</span>
            <span className="text-slate-400">{settings.confidence.toFixed(2)}</span>
          </label>
          <input
            type="range"
            min="0.3"
            max="1"
            step="0.05"
            value={settings.confidence}
            onChange={(e) => update('confidence', e.target.value)}
            className="w-full accent-cyan-500"
          />
        </div>
        <div>
          <label className="text-[10px] text-slate-500 flex justify-between">
            <span>Smoothing</span>
            <span className="text-slate-400">{settings.smoothing.toFixed(2)}</span>
          </label>
          <input
            type="range"
            min="0"
            max="0.95"
            step="0.05"
            value={settings.smoothing}
            onChange={(e) => update('smoothing', e.target.value)}
            className="w-full accent-cyan-500"
          />
        </div>
      </div>
    </div>
  )
}
