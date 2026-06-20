export default function ActionLog({ log }) {
  return (
    <div className="glass rounded-xl p-3 glow h-full">
      <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
        Action Log
      </h2>
      <div className="space-y-1 max-h-[500px] overflow-y-auto">
        {log.length === 0 ? (
          <p className="text-slate-600 text-xs italic">No actions yet...</p>
        ) : (
          log.map((entry, i) => (
            <div
              key={i}
              className="flex items-center justify-between text-xs py-1.5 px-2 rounded bg-white/5"
            >
              <span className="text-cyan-300 font-medium">{entry.gesture}</span>
              <div className="flex items-center gap-3">
                <span className="text-slate-500">{(entry.confidence * 100).toFixed(0)}%</span>
                <span className="text-slate-600">{entry.time}</span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
