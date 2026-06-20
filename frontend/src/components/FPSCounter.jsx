export default function FPSCounter({ fps }) {
  const color = fps > 20 ? 'text-emerald-400' : fps > 10 ? 'text-yellow-400' : 'text-red-400'
  return (
    <div className="glass rounded-xl p-3 glow">
      <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
        FPS
      </h2>
      <p className={`text-3xl font-bold ${color}`}>{fps.toFixed(1)}</p>
    </div>
  )
}
