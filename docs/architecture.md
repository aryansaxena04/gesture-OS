# GestureOS Architecture

## Overview

GestureOS is a real-time web application that uses computer vision to detect hand gestures from a webcam feed and maps them to desktop automation actions. A 3D digital twin of the user's hand is rendered in the browser for visual feedback.

## System Flow

```
┌─────────────────────────────────────────────────────────┐
│                    Backend (Python)                      │
│                                                         │
│  Camera ──► OpenCV ──► MediaPipe Hands ──► Landmarks    │
│                           │                             │
│                    Gesture Engine                        │
│                     ├─ Smoothing                        │
│                     ├─ Classification                   │
│                     └─ Cooldown Check                   │
│                           │                             │
│                    Desktop Actions                       │
│                     ├─ pyautogui                        │
│                     ├─ keyboard                         │
│                     └─ subprocess                       │
│                           │                             │
│                    WebSocket ──────────────────┐        │
└─────────────────────────────────────────────────┘        │
                                                          │
┌─────────────────────────────────────────────────────────┐│
│                  Frontend (React/Vite)                   ││
│                                                         ││
│  WebSocket ◄───────────────────────────────              ││
│      │                                                  │
│  React State                                            │
│   ├─ CameraFeed (MJPEG stream)                          │
│   ├─ HandModel3D (Three.js / R3F)                      │
│   ├─ GestureDisplay                                     │
│   ├─ FPSCounter                                         │
│   ├─ ActionLog                                          │
│   ├─ ControlToggle                                      │
│   └─ SettingsPanel                                      │
└─────────────────────────────────────────────────────────┘
```

## Backend Modules

### Camera (`camera/capture.py`)
- Threaded video capture using OpenCV
- Separate thread reads frames continuously
- Thread-safe frame access via locking
- Configurable resolution and FPS

### Hand Detection (`detection/hand_detector.py`)
- MediaPipe Hands with 21 landmarks per hand
- Supports up to 2 hands simultaneously
- Draws landmarks and connections on the frame
- Returns normalized landmark coordinates

### Gesture Engine (`gesture/engine.py`)
- **Smoothing**: Exponential moving average on landmark positions to reduce jitter
- **Classification**: Rule-based gesture detection using finger states and hand geometry
- **Cooldown**: Prevents repeated triggering within a configurable time window
- **Confidence**: Each gesture gets a confidence score; only triggers above threshold

### Desktop Actions (`desktop/actions.py`)
- Maps each gesture to a Windows desktop action
- Uses `pyautogui` for keyboard hotkeys and media control
- Uses `keyboard` library for media play/pause
- Uses `subprocess` for launching applications
- Thread-safe action history buffer

### WebSocket Manager (`websocket/manager.py`)
- Maintains set of connected WebSocket clients
- Broadcasts gesture data to all clients
- Automatic cleanup of dead connections

### Main Server (`main.py`)
- FastAPI application with CORS middleware
- `/ws/hand` WebSocket endpoint
- Additional REST endpoints for health, gesture list, control state
- Background task processes camera frames and runs the full pipeline

## Frontend Modules

### WebSocket Hook (`hooks/useWebSocket.js`)
- Auto-connects to backend WebSocket
- Reconnects on disconnect with 2s backoff
- Parses incoming JSON messages into React state

### Camera Feed (`components/CameraFeed.jsx`)
- Renders base64-encoded JPEG frames from backend
- Shows annotated video with hand landmarks drawn

### 3D Hand Model (`components/HandModel3D.jsx`)
- **React Three Fiber** scene with programmatic hand
- Sphere joints at each of the 21 landmarks
- Cylinder bones connecting joints per MediaPipe topology
- Lerp-based smooth interpolation between frames
- OrbitControls for manual camera rotation
- Ambient + directional + point lighting

### Gesture Display (`components/GestureDisplay.jsx`)
- Shows current detected gesture with icon
- Color-coded confidence indicator

### Action Log (`components/ActionLog.jsx`)
- Scrollable list of recent triggered actions
- Timestamps and confidence shown per entry

### Control Toggle (`components/ControlToggle.jsx`)
- Enables/disables desktop action execution
- Sends control state to backend via REST POST

### Settings Panel (`components/SettingsPanel.jsx`)
- Sliders for cooldown, confidence threshold, smoothing factor
- Values communicated to backend on change

## Performance Considerations

- **WebSocket instead of polling** reduces latency and bandwidth
- **Threaded camera capture** prevents frame drops
- **JPEG compression (70%)** on streamed frames reduces WebSocket payload
- **Landmark smoothing** via EMA reduces visual jitter without adding latency
- **30ms sleep** in processing loop limits CPU usage to ~33 FPS

## Future Improvements

- Swap rule-based gesture engine for TensorFlow Lite classifier
- Replace programmatic hand with rigged .glb model for higher visual fidelity
- Add gesture recording / replay for calibration
- Support multi-monitor and multi-hand scenarios
- Electron wrapper for standalone desktop app distribution
