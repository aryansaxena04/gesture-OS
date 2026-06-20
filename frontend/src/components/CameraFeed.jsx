export default function CameraFeed({ frame }) {
  return (
    <div className="glass rounded-xl p-3 glow">
      <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
        Live Camera Feed
      </h2>
      <div className="relative bg-black/40 rounded-lg overflow-hidden aspect-video">
        {frame ? (
          <img
            src={`data:image/jpeg;base64,${frame}`}
            alt="Camera feed with hand landmarks"
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="flex items-center justify-center h-full text-slate-500 text-sm">
            Waiting for camera feed...
          </div>
        )}
      </div>
    </div>
  )
}
