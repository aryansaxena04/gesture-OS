const confidenceColor = (c) => {
  if (c > 0.8) return 'text-emerald-400'
  if (c > 0.5) return 'text-yellow-400'
  return 'text-red-400'
}

const GESTURE_ICONS = {
  'Swipe Left': '◀',
  'Swipe Right': '▶',
  'Open Palm': '🖐',
  'Closed Fist': '✊',
  'Pinch': '🤏',
  'Two Fingers': '✌',
  'Thumbs Up': '👍',
  'No Gesture': '·',
}

export default function GestureDisplay({ gesture, confidence }) {
  const icon = GESTURE_ICONS[gesture] || '·'
  return (
    <div className="glass rounded-xl p-3 glow">
      <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
        Gesture
      </h2>
      <div className="flex items-center gap-3">
        <span className="text-3xl">{icon}</span>
        <div>
          <p className="text-lg font-bold text-white">{gesture}</p>
          <p className={`text-xs font-medium ${confidenceColor(confidence)}`}>
            {(confidence * 100).toFixed(0)}% confidence
          </p>
        </div>
      </div>
    </div>
  )
}
