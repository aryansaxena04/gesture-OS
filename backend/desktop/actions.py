import os
import threading
import subprocess
import pyautogui
import keyboard
from ..logger import logger
from ..gesture.gestures import GestureType
from ..config import settings

pyautogui.FAILSAFE = False

class DesktopActionManager:
    def __init__(self):
        self.enabled = settings.DESKTOP_CONTROL_ENABLED
        self.action_history = []
        self.max_history = 50
        self.lock = threading.Lock()

    def _add_to_history(self, action, gesture):
        with self.lock:
            self.action_history.append({
                "action": action,
                "gesture": gesture,
                "timestamp": __import__("time").time()
            })
            if len(self.action_history) > self.max_history:
                self.action_history.pop(0)

    def get_history(self):
        with self.lock:
            return list(self.action_history)

    def execute(self, gesture: GestureType):
        if not self.enabled:
            logger.info(f"Desktop control disabled, ignoring: {gesture}")
            return {"status": "disabled", "gesture": gesture}

        gesture_map = {
            GestureType.SWIPE_LEFT: self._switch_tab_left,
            GestureType.SWIPE_RIGHT: self._switch_tab_right,
            GestureType.OPEN_PALM: self._volume_up,
            GestureType.CLOSED_FIST: self._pause_media,
            GestureType.PINCH: self._open_chrome,
            GestureType.TWO_FINGERS: self._scroll,
            GestureType.THUMBS_UP: self._take_screenshot,
        }

        action_fn = gesture_map.get(gesture)
        if action_fn is None:
            return {"status": "unknown", "gesture": gesture}

        try:
            action_fn()
            action_name = gesture.replace(" ", "_")
            self._add_to_history(action_name, gesture)
            logger.info(f"Executed: {gesture}")
            return {"status": "ok", "gesture": gesture}
        except Exception as e:
            logger.error(f"Failed to execute {gesture}: {e}")
            return {"status": "error", "gesture": gesture, "error": str(e)}

    def _switch_tab_left(self):
        pyautogui.hotkey("ctrl", "shift", "tab")

    def _switch_tab_right(self):
        pyautogui.hotkey("ctrl", "tab")

    def _volume_up(self):
        pyautogui.press("volumeup")

    def _pause_media(self):
        keyboard.send("play/pause media")

    def _open_chrome(self):
        subprocess.Popen("start chrome", shell=True)

    def _scroll(self):
        pyautogui.scroll(-30)

    def _take_screenshot(self):
        os.makedirs("screenshots", exist_ok=True)
        screenshot = pyautogui.screenshot()
        timestamp = __import__("time").strftime("%Y%m%d_%H%M%S")
        path = os.path.join(os.path.abspath("screenshots"), f"screenshot_{timestamp}.png")
        screenshot.save(path)
        logger.info(f"Screenshot saved: {path}")

    def set_enabled(self, enabled: bool):
        self.enabled = enabled
        logger.info(f"Desktop control {'enabled' if enabled else 'disabled'}")
