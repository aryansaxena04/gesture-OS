import cv2
import numpy as np
import os
from ..logger import logger

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (0, 9), (9, 10), (10, 11), (11, 12),
    (0, 13), (13, 14), (14, 15), (15, 16),
    (0, 17), (17, 18), (18, 19), (19, 20),
]

class HandDetector:
    def __init__(self):
        self.mp = None
        self.backend = None
        self.results = None
        self.annotated_frame = None
        self.hands = None
        self._initialized = False

    def _ensure_init(self):
        if self._initialized:
            return
        import mediapipe as mp
        self.mp = mp
        if hasattr(mp, "solutions"):
            self._init_solutions()
        elif hasattr(mp, "tasks"):
            self._init_tasks()
        else:
            raise ImportError("mediapipe not available (no solutions or tasks)")
        self._initialized = True

    def _init_solutions(self):
        from mediapipe import solutions
        self.backend = "solutions"
        self.mp_hands = solutions.hands
        self.mp_draw = solutions.drawing_utils
        self.mp_draw_styles = solutions.drawing_styles
        self.hands = solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5,
            model_complexity=0
        )
        logger.info("Using mediapipe solutions backend")

    def _init_tasks(self):
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision
        self.backend = "tasks"
        model_path = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")
        if not os.path.exists(model_path):
            logger.info("Downloading hand model (~15MB)...")
            import urllib.request
            url = ("https://storage.googleapis.com/mediapipe-models/"
                   "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task")
            urllib.request.urlretrieve(url, model_path)
        options = vision.HandLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=model_path),
            running_mode=vision.RunningMode.IMAGE,
            num_hands=2,
            min_hand_detection_confidence=0.7,
            min_tracking_confidence=0.5,
        )
        self._tasks_vision = vision
        self.hands = vision.HandLandmarker.create_from_options(options)
        logger.info("Using mediapipe tasks backend")

    def _draw_landmarks(self, image, landmarks):
        h, w, _ = image.shape
        for conn in HAND_CONNECTIONS:
            p1 = (int(landmarks[conn[0]].x * w), int(landmarks[conn[0]].y * h))
            p2 = (int(landmarks[conn[1]].x * w), int(landmarks[conn[1]].y * h))
            cv2.line(image, p1, p2, (100, 200, 100), 2)
        for lm in landmarks:
            cx, cy = int(lm.x * w), int(lm.y * h)
            cv2.circle(image, (cx, cy), 5, (0, 255, 0), -1)

    def process(self, frame):
        self._ensure_init()
        if self.backend == "solutions":
            return self._process_solutions(frame)
        return self._process_tasks(frame)

    def _process_solutions(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        self.results = self.hands.process(rgb)
        rgb.flags.writeable = True
        annotated = frame.copy()
        if self.results.multi_hand_landmarks:
            for hand_landmarks in self.results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    annotated,
                    hand_landmarks,
                    self.mp_draw_styles.get_default_hand_landmarks_style(),
                    self.mp_draw_styles.get_default_hand_connections_style()
                )
        self.annotated_frame = annotated
        return annotated

    def _process_tasks(self, frame):
        import mediapipe as mp
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self.hands.detect(mp_image)
        annotated = frame.copy()
        if result and result.hand_landmarks:
            for hand_landmarks in result.hand_landmarks:
                self._draw_landmarks(annotated, hand_landmarks)
            self.results = result
        else:
            self.results = None
        self.annotated_frame = annotated
        return annotated

    def get_landmarks(self):
        if not self._initialized:
            return []
        if self.backend == "solutions":
            return self._get_landmarks_solutions()
        return self._get_landmarks_tasks()

    def _get_landmarks_solutions(self):
        if not self.results or not self.results.multi_hand_landmarks:
            return []
        landmarks = []
        for hand in self.results.multi_hand_landmarks:
            hand_data = [{"x": lm.x, "y": lm.y, "z": lm.z} for lm in hand.landmark]
            landmarks.append(hand_data)
        return landmarks

    def _get_landmarks_tasks(self):
        if not self.results or not self.results.hand_landmarks:
            return []
        landmarks = []
        for hand in self.results.hand_landmarks:
            hand_data = [{"x": lm.x, "y": lm.y, "z": lm.z} for lm in hand]
            landmarks.append(hand_data)
        return landmarks

    def close(self):
        if self.hands:
            self.hands.close()
        logger.info("Hand detector closed")
