from enum import Enum

class GestureType(str, Enum):
    NONE = "none"
    SWIPE_LEFT = "swipe_left"
    SWIPE_RIGHT = "swipe_right"
    OPEN_PALM = "open_palm"
    CLOSED_FIST = "closed_fist"
    PINCH = "pinch"
    TWO_FINGERS = "two_fingers"
    THUMBS_UP = "thumbs_up"

GESTURE_LABELS = {
    GestureType.NONE: "No Gesture",
    GestureType.SWIPE_LEFT: "Swipe Left",
    GestureType.SWIPE_RIGHT: "Swipe Right",
    GestureType.OPEN_PALM: "Open Palm",
    GestureType.CLOSED_FIST: "Closed Fist",
    GestureType.PINCH: "Pinch",
    GestureType.TWO_FINGERS: "Two Fingers",
    GestureType.THUMBS_UP: "Thumbs Up",
}

GESTURE_DESCRIPTIONS = {
    GestureType.SWIPE_LEFT: "Previous tab",
    GestureType.SWIPE_RIGHT: "Next tab",
    GestureType.OPEN_PALM: "Volume up",
    GestureType.CLOSED_FIST: "Play / Pause",
    GestureType.PINCH: "Open Chrome",
    GestureType.TWO_FINGERS: "Scroll page",
    GestureType.THUMBS_UP: "Take screenshot",
}
