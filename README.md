# GestureOS – Hand Gesture Desktop Controller

Control your Windows desktop using hand gestures captured via webcam. Tracks hand landmarks with MediaPipe, renders a 3D hand model with React Three Fiber, and maps gestures to keyboard shortcuts.

## Architecture

```
Your Hand → Webcam → OpenCV → MediaPipe (21 landmarks) → Gesture Engine → Desktop Action
                                                              ↓
                                                        WebSocket
                                                              ↓
                                                  React Three Fiber 3D Hand
                                                  Tailwind Dashboard
```

## Tech Stack

| Layer | Technology | Role |
|-------|-----------|------|
| **Backend** | Python + FastAPI | REST API + WebSocket server |
| | Uvicorn | ASGI server runner |
| | OpenCV-Python | Camera capture + image processing |
| | MediaPipe (0.10.x) | Hand landmark detection (21 points) |
| | NumPy | Vector math for gesture engine |
| | PyAutoGUI | Desktop actions (keyboard, scroll, screenshot) |
| | Keyboard | Media play/pause |
| | Pillow | Screenshot capture (pyautogui dep) |
| **Frontend** | React 18 | UI framework |
| | Vite | Dev server + bundler |
| | Three.js + React Three Fiber | 3D programmatic hand model |
| | @react-three/drei | 3D utilities (OrbitControls, Float) |
| | Tailwind CSS | Styling |
| **Protocol** | WebSocket | Real-time frame + landmark streaming |

## Gesture Map

| Gesture | Action | Windows Implementation |
|---------|--------|----------------------|
| 👈 Swipe Left | Previous browser tab | `Ctrl+Shift+Tab` |
| 👉 Swipe Right | Next browser tab | `Ctrl+Tab` |
| 🖐 Open Palm | Volume up | `VolumeUp` key |
| ✊ Closed Fist | Play / Pause media | Media play/pause key |
| 🤏 Pinch | Open Chrome | `start chrome` (subprocess) |
| ✌ Two Fingers | Scroll page down | `pyautogui.scroll(-30)` |
| 👍 Thumbs Up | Take screenshot | `pyautogui.screenshot().save()` |

## Project Structure

```
gesture-os/
├── .github/workflows/deploy.yml   # GitHub Actions → GitHub Pages
├── .gitignore
├── README.md
├── setup.ps1                      # Windows setup script
├── run.py                         # Backend entry point
│
├── backend/
│   ├── main.py                    # FastAPI server, WebSocket endpoint, processing loop
│   ├── config.py                  # Environment settings (cooldown, confidence, smoothing)
│   ├── logger.py                  # Logging (stdout with timestamps)
│   ├── requirements.txt           # 8 Python dependencies
│   ├── .env                       # Default config
│   ├── __init__.py
│   ├── camera/
│   │   └── capture.py             # Threaded OpenCV camera reader
│   ├── detection/
│   │   └── hand_detector.py       # MediaPipe 21-landmark hand tracker
│   ├── gesture/
│   │   ├── engine.py              # EMA smoothing → finger state → classification → cooldown
│   │   └── gestures.py            # 7 gesture enum + labels + descriptions
│   ├── desktop/
│   │   └── actions.py             # pyautogui + keyboard desktop automation
│   └── websocket/
│       └── manager.py             # WebSocket connection pool + broadcast
│
├── frontend/
│   ├── package.json               # 4 deps + 5 devDeps
│   ├── vite.config.js             # Dev server with proxy to backend
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   ├── public/
│   └── src/
│       ├── main.jsx               # React root
│       ├── index.css              # Tailwind + glass/glow CSS
│       ├── App.jsx                # Dashboard layout, state
│       ├── hooks/
│       │   └── useWebSocket.js    # Auto-reconnecting WebSocket hook
│       └── components/
│           ├── CameraFeed.jsx     # MJPEG stream display
│           ├── HandModel3D.jsx    # R3F programmatic 3D hand (21 joints + bones)
│           ├── GestureDisplay.jsx # Gesture name + confidence badge
│           ├── FPSCounter.jsx     # Color-coded FPS
│           ├── ActionLog.jsx      # Scrollable action history
│           ├── ControlToggle.jsx  # Desktop control ON/OFF
│           ├── SettingsPanel.jsx  # Cooldown/confidence/smoothing sliders
│           └── Toast.jsx         # Screenshot notification popup
│
├── docs/
│   └── architecture.md            # Full system documentation
│
└── models/                        # Placeholder for .glb assets

Total: 35 files
```

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Webcam

### Backend
```bash
cd gesture-os
python -m venv backend\venv
.\backend\venv\Scripts\pip install -r backend\requirements.txt
.\backend\venv\Scripts\python run.py
```

### Frontend
```bash
cd gesture-os\frontend
npm install
npm run dev
```

Open **http://localhost:5173** in your browser.

## Upload to GitHub

```bash
cd gesture-os
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/gesture-os.git
git branch -M main
git push -u origin main
```

## Deploy Frontend to GitHub Pages

**Note:** GitHub Pages is static-only. It can serve the React frontend, but the Python backend must run on your local machine or a VPS.

1. Go to your repo on GitHub.com → **Settings** → **Pages**
2. Under "Source", select **GitHub Actions**
3. Push to `main` — the `.github/workflows/deploy.yml` auto-deploys the frontend
4. Your dashboard will be at `https://YOUR_USERNAME.github.io/gesture-os/`
5. The WebSocket will show "Disconnected" unless you have the backend running and update `useWebSocket.js` with your server's URL

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `CAMERA_ID` | 0 | Camera index |
| `CAMERA_WIDTH` | 640 | Capture width |
| `CAMERA_HEIGHT` | 480 | Capture height |
| `GESTURE_COOLDOWN` | 0.8s | Min time between same gesture triggers |
| `CONFIDENCE_THRESHOLD` | 0.85 | Min confidence to trigger action |
| `SMOOTHING_FACTOR` | 0.6 | Landmark EMA smoothing (0-1) |




