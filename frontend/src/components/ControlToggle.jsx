export default function ControlToggle({ on, setOn }) {
  return (
    <div className="glass rounded-xl p-3 glow">
      <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
        Desktop Control
      </h2>
      <button
        onClick={() => setOn(!on)}
        className={`relative w-full py-2 px-4 rounded-lg font-semibold text-sm transition-all duration-300 ${
          on
            ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
            : 'bg-slate-700/30 text-slate-400 border border-slate-600/20'
        }`}
      >
        <span className="flex items-center justify-center gap-2">
          <span className={`w-2 h-2 rounded-full ${on ? 'bg-emerald-400' : 'bg-slate-500'}`} />
          {on ? 'ENABLED' : 'DISABLED'}
        </span>
      </button>
    </div>
  )
}
