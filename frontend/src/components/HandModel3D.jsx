import { useRef, useMemo, useEffect, useState } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Float } from '@react-three/drei'
import * as THREE from 'three'

const CONNECTIONS = [
  [0, 1], [1, 2], [2, 3], [3, 4],
  [0, 5], [5, 6], [6, 7], [7, 8],
  [0, 9], [9, 10], [10, 11], [11, 12],
  [0, 13], [13, 14], [14, 15], [15, 16],
  [0, 17], [17, 18], [18, 19], [19, 20],
]

const PALM_INDICES = [0, 5, 9, 13, 17]
const FINGER_COLORS = ['#f4a460', '#f4a460', '#f4a460', '#f4a460', '#f4a460']
const JOINT_COLOR = '#e8925a'
const BONE_COLOR = '#d48450'

function mapLandmarks(landmarks, palmCenter, scale) {
  if (!landmarks || landmarks.length === 0) {
    const base = Array.from({ length: 21 }, (_, i) => {
      const angle = (i / 21) * Math.PI * 2
      const r = 0.3 + (i % 5) * 0.06
      return new THREE.Vector3(
        Math.cos(angle) * r,
        (Math.floor(i / 5) - 2) * 0.12,
        Math.sin(angle) * r * 0.5
      )
    })
    return base
  }

  const lm = landmarks[0]
  const pts = lm.map((p) => {
    const x = (p.x - 0.5) * scale
    const y = -(p.y - 0.5) * scale
    const z = -p.z * scale * 0.5
    return new THREE.Vector3(x, y, z)
  })

  const cx = PALM_INDICES.reduce((s, i) => s + pts[i].x, 0) / PALM_INDICES.length
  const cy = PALM_INDICES.reduce((s, i) => s + pts[i].y, 0) / PALM_INDICES.length
  const cz = PALM_INDICES.reduce((s, i) => s + pts[i].z, 0) / PALM_INDICES.length
  palmCenter.set(cx, cy, cz)

  return pts
}

function Bone({ start, end }) {
  const ref = useRef()
  const vec = useMemo(() => new THREE.Vector3(), [])
  const mid = useMemo(() => new THREE.Vector3(), [])
  const dir = useMemo(() => new THREE.Vector3(), [])

  useEffect(() => {
    if (!ref.current || !start || !end) return
    vec.copy(end).sub(start)
    const len = vec.length()
    if (len < 0.001) return
    mid.copy(start).add(end).multiplyScalar(0.5)
    dir.copy(vec).normalize()
    ref.current.position.copy(mid)
    ref.current.scale.y = len
    ref.current.quaternion.setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      dir
    )
  }, [start, end, vec, mid, dir])

  return (
    <mesh ref={ref} scale={[0.025, 1, 0.025]}>
      <cylinderGeometry args={[1, 0.8, 1, 6]} />
      <meshStandardMaterial color={BONE_COLOR} roughness={0.6} />
    </mesh>
  )
}

function Joint({ position }) {
  return (
    <mesh position={position}>
      <sphereGeometry args={[0.035, 12, 12]} />
      <meshStandardMaterial color={JOINT_COLOR} roughness={0.4} />
    </mesh>
  )
}

function PalmMesh({ points }) {
  if (!points || points.length < 21) return null
  const palmPts = PALM_INDICES.map((i) => points[i])
  if (palmPts.some((p) => !p)) return null

  const shape = useMemo(() => {
    const s = new THREE.Shape()
    const center = new THREE.Vector3()
    palmPts.forEach((p) => center.add(p))
    center.divideScalar(palmPts.length)

    const angles = palmPts.map((p) => {
      const dx = p.x - center.x
      const dy = p.y - center.y
      return Math.atan2(dy, dx)
    })

    const order = palmPts.map((_, i) => i)
    order.sort((a, b) => angles[a] - angles[b])

    s.moveTo(palmPts[order[0]].x, palmPts[order[0]].y)
    for (let i = 1; i < order.length; i++) {
      s.lineTo(palmPts[order[i]].x, palmPts[order[i]].y)
    }
    s.closePath()
    return s
  }, [palmPts])

  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, points[0]?.z || 0]}>
      <shapeGeometry args={[shape]} />
      <meshStandardMaterial color="#d48450" roughness={0.7} transparent opacity={0.25} side={THREE.DoubleSide} />
    </mesh>
  )
}

function HandSkeleton({ landmarks }) {
  const palmCenter = useRef(new THREE.Vector3())
  const pointsRef = useRef([])
  const targetPoints = useRef([])
  const [points, setPoints] = useState([])

  const scale = 1.8

  useEffect(() => {
    targetPoints.current = mapLandmarks(landmarks, palmCenter.current, scale)
  }, [landmarks, scale])

  useFrame((_, delta) => {
    if (targetPoints.current.length === 0) return
    if (pointsRef.current.length === 0) {
      pointsRef.current = targetPoints.current.map((p) => p.clone())
    }
    const speed = 1 - Math.exp(-delta * 8)
    for (let i = 0; i < targetPoints.current.length; i++) {
      if (targetPoints.current[i] && pointsRef.current[i]) {
        pointsRef.current[i].lerp(targetPoints.current[i], speed)
      }
    }
    setPoints([...pointsRef.current])
  })

  const joints = useMemo(
    () =>
      points.map((p, i) => <Joint key={`j-${i}`} position={p} />),
    [points]
  )

  const bones = useMemo(
    () =>
      CONNECTIONS.map(([i, j], idx) => {
        if (!points[i] || !points[j]) return null
        return <Bone key={`b-${idx}`} start={points[i]} end={points[j]} />
      }),
    [points]
  )

  return (
    <group>
      <PalmMesh points={points} />
      {bones}
      {joints}
    </group>
  )
}

function HandEnvironment() {
  return (
    <>
      <ambientLight intensity={0.6} />
      <directionalLight position={[2, 3, 4]} intensity={1.2} />
      <directionalLight position={[-2, -1, 3]} intensity={0.4} />
      <pointLight position={[0, 2, -2]} intensity={0.3} color="#06b6d4" />
    </>
  )
}

function FloorGrid() {
  return (
    <gridHelper
      args={[4, 12, '#1e293b', '#0f172a']}
      position={[0, -1.2, 0]}
    />
  )
}

function InfoOverlay({ landmarkCount }) {
  return (
    <div className="absolute bottom-3 left-3 right-3 flex justify-between text-[10px] text-slate-600 pointer-events-none">
      <span>3D Hand Model</span>
      <span>{landmarkCount > 0 ? `${landmarkCount} landmarks tracked` : 'No hand detected'}</span>
    </div>
  )
}

export default function HandModel3D({ landmarks, rotation }) {
  const [landmarkCount, setLandmarkCount] = useState(0)

  useEffect(() => {
    if (landmarks && landmarks.length > 0 && landmarks[0]) {
      setLandmarkCount(landmarks[0].length)
    } else {
      setLandmarkCount(0)
    }
  }, [landmarks])

  return (
    <div className="glass rounded-xl p-3 glow relative">
      <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
        Digital Twin
      </h2>
      <div className="bg-black/30 rounded-lg overflow-hidden" style={{ height: 280 }}>
        <Canvas camera={{ position: [0, 0, 2.5], fov: 40 }}>
          <HandEnvironment />
          <Float speed={1.2} rotationIntensity={0.1} floatIntensity={0.2}>
            <HandSkeleton landmarks={landmarks} />
          </Float>
          <FloorGrid />
          <OrbitControls
            enablePan={false}
            minDistance={1.5}
            maxDistance={5}
            autoRotate={false}
          />
        </Canvas>
      </div>
      <InfoOverlay landmarkCount={landmarkCount} />
    </div>
  )
}
