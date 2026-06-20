export default function Toast({ message }) {
  if (!message) return null
  return (
    <div className="fixed top-6 left-1/2 -translate-x-1/2 z-50 animate-[fadeIn_0.2s_ease-out]">
      <div className="glass rounded-xl px-6 py-3 shadow-lg border border-cyan-500/30">
        <p className="text-lg font-semibold text-cyan-300 whitespace-nowrap">{message}</p>
      </div>
    </div>
  )
}
