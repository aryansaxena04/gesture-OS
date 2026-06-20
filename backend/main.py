import asyncio
import base64
import cv2
import json
import time
import math
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .logger import logger
from .config import settings
from .camera.capture import CameraCapture
from .detection.hand_detector import HandDetector
from .gesture.engine import GestureEngine
from .gesture.gestures import GestureType, GESTURE_LABELS, GESTURE_DESCRIPTIONS
from .desktop.actions import DesktopActionManager
from .websocket.manager import WebSocketManager

camera = CameraCapture()
detector = HandDetector()
engine = GestureEngine()
actions = DesktopActionManager()
ws_manager = WebSocketManager()

def compute_rotation(landmarks):
    if not landmarks or len(landmarks) == 0:
        return {"x": 0, "y": 0, "z": 0}
    lm = landmarks[0]
    wrist = lm[0]
    index_mcp = lm[5]
    pinky_mcp = lm[17]
    dx = index_mcp["x"] - pinky_mcp["x"]
    dy = index_mcp["y"] - pinky_mcp["y"]
    roll = math.atan2(dy, dx)
    pitch = math.atan2(lm[9]["z"] - wrist["z"], lm[9]["y"] - wrist["y"])
    yaw = math.atan2(lm[5]["x"] - wrist["x"], lm[5]["z"] - wrist["z"] + 1)
    return {"x": pitch, "y": yaw, "z": roll}

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting GestureOS backend...")
    if not camera.start():
        logger.warning("Camera not available - running in demo mode")
    task = asyncio.create_task(process_frames())
    yield
    task.cancel()
    logger.info("Shutting down GestureOS backend...")
    camera.stop()
    detector.close()

app = FastAPI(title="GestureOS", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"app": "GestureOS", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "ok", "camera": camera.running}

@app.get("/gestures")
def list_gestures():
    return {
        gesture.value: {
            "label": GESTURE_LABELS[gesture],
            "description": GESTURE_DESCRIPTIONS.get(gesture, ""),
        }
        for gesture in GestureType
    }

@app.get("/history")
def get_history():
    return {"actions": actions.get_history()}

@app.post("/control/{state}")
def set_control(state: str):
    enabled = state == "on"
    actions.set_enabled(enabled)
    return {"desktop_control": enabled}

async def process_frames():
    frame_count = 0
    fps_start = time.time()
    fps = 0

    while True:
        frame = camera.get_frame()
        if frame is None:
            await asyncio.sleep(0.03)
            continue

        frame_count += 1
        elapsed = time.time() - fps_start
        if elapsed >= 1.0:
            fps = frame_count / elapsed
            frame_count = 0
            fps_start = time.time()

        frame = cv2.flip(frame, 1)
        annotated = detector.process(frame)
        landmarks = detector.get_landmarks()

        smoothed = engine.smooth_landmarks(landmarks)
        gesture, confidence = engine.classify(smoothed)

        toast = None
        if gesture != GestureType.NONE and engine.should_trigger(gesture):
            result = actions.execute(gesture)
            if gesture == GestureType.THUMBS_UP:
                toast = "📸 Screenshot taken!"
            elif result.get("status") == "ok":
                toast = f"⚡ {gesture.value.replace('_', ' ').title()}"
            engine.reset_swipe()

        _, buffer = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 70])
        jpg_bytes = base64.b64encode(buffer.tobytes()).decode("utf-8")

        rotation = compute_rotation(smoothed)

        data = {
            "gesture": gesture.value,
            "gesture_label": GESTURE_LABELS.get(gesture, "None"),
            "confidence": round(confidence, 3),
            "landmarks": landmarks,
            "rotation": rotation,
            "fps": round(fps, 1),
            "frame": jpg_bytes,
            "toast": toast,
        }

        await ws_manager.broadcast(data)
        await asyncio.sleep(0.03)

@app.websocket("/ws/hand")
async def hand_websocket(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            _ = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
