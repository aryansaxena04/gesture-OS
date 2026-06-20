import time
import numpy as np
from collections import deque
from ..logger import logger
from ..config import settings
from .gestures import GestureType

class GestureEngine:
    def __init__(self):
        self.cooldown = settings.GESTURE_COOLDOWN
        self.confidence_threshold = settings.CONFIDENCE_THRESHOLD
        self.smoothing_factor = settings.SMOOTHING_FACTOR

        self.last_gesture = GestureType.NONE
        self.last_trigger_time = 0.0
        self.current_gesture = GestureType.NONE
        self.confidence = 0.0

        self.smoothed_landmarks = None
        self.swipe_positions = deque(maxlen=10)
        self.swipe_reset_counter = 0

    def smooth_landmarks(self, landmarks):
        if not landmarks or len(landmarks) == 0:
            return landmarks
        if self.smoothed_landmarks is None:
            self.smoothed_landmarks = landmarks
            return landmarks
        smoothed = []
        for h in range(min(len(landmarks), len(self.smoothed_landmarks))):
            hand = []
            for i in range(min(len(landmarks[h]), len(self.smoothed_landmarks[h]))):
                lm = landmarks[h][i]
                prev = self.smoothed_landmarks[h][i]
                hand.append({
                    "x": prev["x"] * self.smoothing_factor + lm["x"] * (1 - self.smoothing_factor),
                    "y": prev["y"] * self.smoothing_factor + lm["y"] * (1 - self.smoothing_factor),
                    "z": prev["z"] * self.smoothing_factor + lm["z"] * (1 - self.smoothing_factor),
                })
            smoothed.append(hand)
        self.smoothed_landmarks = smoothed
        return smoothed

    def _dist(self, a, b):
        return np.sqrt((a["x"] - b["x"])**2 + (a["y"] - b["y"])**2 + (a["z"] - b["z"])**2)

    def _palm_center(self, lm):
        idx = [5, 9, 13, 17]
        return {"x": sum(lm[i]["x"] for i in idx) / 4,
                "y": sum(lm[i]["y"] for i in idx) / 4,
                "z": sum(lm[i]["z"] for i in idx) / 4}

    def _finger_angles(self, lm):
        tips = [4, 8, 12, 16, 20]
        dips = [3, 6, 10, 14, 18]
        mcps = [1, 5, 9, 13, 17]
        palm = self._palm_center(lm)
        result = []
        for i in range(5):
            if i == 0:
                dist_to_palm = self._dist(lm[tips[i]], palm)
                result.append(dist_to_palm > 0.1)
            else:
                result.append(lm[tips[i]]["y"] < lm[dips[i]]["y"])
        return result

    def _count_extended(self, lm):
        return sum(self._finger_angles(lm))

    def classify(self, landmarks):
        if not landmarks or len(landmarks) == 0:
            self.current_gesture = GestureType.NONE
            self.confidence = 0.0
            return self.current_gesture, self.confidence

        lm = landmarks[0]
        extended = self._finger_angles(lm)
        count = sum(extended)
        palm = self._palm_center(lm)
        thumb_ext, idx_ext, mid_ext, ring_ext, pinky_ext = extended

        classified = GestureType.NONE
        confidence = 0.0

        swipe = self._detect_swipe(lm)
        if swipe:
            classified = swipe
            confidence = 0.9
            self.current_gesture = classified
            self.confidence = confidence
            return classified, confidence

        if thumb_ext and not idx_ext and not mid_ext and not ring_ext and not pinky_ext:
            classified = GestureType.THUMBS_UP
            confidence = 0.85

        elif idx_ext and mid_ext and not ring_ext and not pinky_ext and not thumb_ext:
            classified = GestureType.TWO_FINGERS
            confidence = 0.8

        elif thumb_ext and count <= 2:
            d = self._dist(lm[4], lm[8])
            if d < 0.05:
                classified = GestureType.PINCH
                confidence = 0.85

        elif count <= 0:
            classified = GestureType.CLOSED_FIST
            confidence = 0.85

        elif count >= 5:
            classified = GestureType.OPEN_PALM
            confidence = 0.8

        self.current_gesture = classified
        self.confidence = confidence
        return classified, confidence

    def _detect_swipe(self, lm):
        palm = self._palm_center(lm)
        pos = np.array([palm["x"], palm["y"]])
        self.swipe_positions.append(pos)

        if len(self.swipe_positions) < 8:
            return None

        xs = [p[0] for p in self.swipe_positions]
        dx = xs[-1] - xs[0]
        movement = sum(abs(xs[i] - xs[i-1]) for i in range(1, len(xs)))

        if movement < 0.12:
            return None

        if abs(dx) > 0.1:
            return GestureType.SWIPE_LEFT if dx < 0 else GestureType.SWIPE_RIGHT

        return None

    def should_trigger(self, gesture):
        now = time.time()
        if gesture == GestureType.NONE:
            return False
        if gesture == self.last_gesture and (now - self.last_trigger_time) < self.cooldown:
            return False
        if self.confidence < self.confidence_threshold:
            return False
        self.last_gesture = gesture
        self.last_trigger_time = now
        return True

    def reset_swipe(self):
        self.swipe_positions.clear()
