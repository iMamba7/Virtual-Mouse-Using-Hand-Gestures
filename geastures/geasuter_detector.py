import time
import config
from utils.helpers import distance
from collections import deque

class GestureDetector:

    def __init__(self):

         # -------------------------
        # Click States
        # -------------------------
        self.left_click_active = False
        self.right_click_active = False

        # -------------------------
        # Scroll State
        # -------------------------
        self.scrolling = False
        self.scroll_start_y = 0

        self.volume_start_y = 0
        self.volume_active = False
        self.last_volume_time = 0

        self.brightness_active = False
        self.brightness_start_x = 0
        self.last_brightness_time = 0

        self.screenshot_active = False
        self.screenshot_start_time = 0
        self.screenshot_delay = 2.0 
        self.screenshot_taken = False

        # -------------------------
        # Gesture History
        # -------------------------
        self.current_gesture = "NONE"
        self.gesture_frames = 0

        # -------------------------
        # Gesture Constants
        # -------------------------
        self.CLOSED_FIST = [0, 0, 0, 0, 0]
        self.SCROLL_GESTURE = [0, 1, 1, 0, 0]
        self.VOLUME_GESTURE = [1, 1, 1, 0]

        # -------------------------
        # Confirmation Frames
        # -------------------------
        self.REQUIRED_FRAMES = config.GESTURE_CONFIRM_FRAMES

    def _extract_landmarks(self, landmarks, frame_width, frame_height):
         
         return {

        # Thumb
        "thumb_x": int(landmarks.landmark[4].x * frame_width),
        "thumb_y": int(landmarks.landmark[4].y * frame_height),

        # Index Finger
        "index_x": int(landmarks.landmark[8].x * frame_width),
        "index_y": int(landmarks.landmark[8].y * frame_height),

        # Middle Finger
        "middle_x": int(landmarks.landmark[12].x * frame_width),
        "middle_y": int(landmarks.landmark[12].y * frame_height),

        # Palm Center (used for scrolling)
        "scroll_x": int(landmarks.landmark[9].x * frame_width),
        "scroll_y": int(landmarks.landmark[9].y * frame_height)

    }

    def _get_finger_states(self, landmarks):

        fingers = []

        # -------------------------
        # Thumb
        # -------------------------
        thumb_tip = landmarks.landmark[4]
        thumb_ip = landmarks.landmark[3]
        thumb_mcp = landmarks.landmark[2]

        if abs(thumb_tip.x - thumb_mcp.x) > abs(thumb_ip.x - thumb_mcp.x):
            fingers.append(1)
        else:
            fingers.append(0)

        # -------------------------
        # Index
        # -------------------------
        fingers.append(
            1 if landmarks.landmark[8].y < landmarks.landmark[6].y else 0
        )

        # -------------------------
        # Middle
        # -------------------------
        fingers.append(
            1 if landmarks.landmark[12].y < landmarks.landmark[10].y else 0
        )

        # -------------------------
        # Ring
        # -------------------------
        fingers.append(
            1 if landmarks.landmark[16].y < landmarks.landmark[14].y else 0
        )

        # -------------------------
        # Pinky
        # -------------------------
        fingers.append(
            1 if landmarks.landmark[20].y < landmarks.landmark[18].y else 0
        )

        return fingers

    def _get_distances(self, hand):

        thumb_index = distance(
            hand["thumb_x"],
            hand["thumb_y"],
            hand["index_x"],
            hand["index_y"]
        )

        thumb_middle = distance(
            hand["thumb_x"],
            hand["thumb_y"],
            hand["middle_x"],
            hand["middle_y"]
        )

        return {
            "thumb_index": thumb_index,
            "thumb_middle": thumb_middle
        }

    def _detect_gesture(self, fingers, distances):

        # -------------------------
        # LEFT CLICK
        # -------------------------
        if distances["thumb_index"] <= config.CLICK_THRESHOLD:

            return "LEFT_CLICK"

        # -------------------------
        # RIGHT CLICK
        # -------------------------
        if (
            fingers[1] == 0 and
            fingers[2] == 0 and
            fingers[3] == 0 and
            fingers[4] == 0
        ):
            return "RIGHT_CLICK"
        # -------------------------
        # SCROLL
        # -------------------------
        if (
            fingers[1] == 1 and
            fingers[2] == 1 and
            fingers[3] == 0 and
            fingers[4] == 0
        ):
            return "SCROLL"

        # -------------------------
        # VOLUME
        # -------------------------
        if (
            fingers[1] == 1 and
            fingers[2] == 1 and
            fingers[3] == 1 and
            fingers[4] == 0
        ):
            return "VOLUME"
        
        # -------------------------
        # BRIGHTNESS
        # -------------------------
        if (
            fingers[1] == 1 and
            fingers[2] == 1 and
            fingers[3] == 1 and
            fingers[4] == 1
        ):
            return "BRIGHTNESS"
        
        # -------------------------
        # SCREENSHOT
        # -------------------------
        if (
            fingers[1] == 1 and
            fingers[2] == 1 and
            fingers[3] == 1 and
            fingers[4] == 1 and
            distances["thumb_index"] > config.CLICK_THRESHOLD
        ):
            return "SCREENSHOT"
        
        # -------------------------
        # SCREENSHOT
        # -------------------------
        if (
            fingers[0] == 1 and
            fingers[1] == 0 and
            fingers[2] == 0 and
            fingers[3] == 0 and
            fingers[4] == 1
        ):
            return "SNIPPING"

        # -------------------------
        # MOVE
        # Ignore Thumb
        # -------------------------
        if (
            fingers[1] == 1 and
            fingers[2] == 0 and
            fingers[3] == 0 and
            fingers[4] == 0
        ):

            return "MOVE"

        # -------------------------
        # NO GESTURE
        # -------------------------
        return "NONE"

    def _confirm_gesture(self, gesture):

        # Same gesture as previous frame
        if gesture == self.current_gesture:

            self.gesture_frames += 1

        # New gesture detected
        else:

            self.current_gesture = gesture
            self.gesture_frames = 1

        # Gesture confirmed
        if self.gesture_frames >= self.REQUIRED_FRAMES:

            return True

        return False

    def _process_gesture(self, gesture, hand):

        # -------------------------
        # LEFT CLICK
        # -------------------------
        if gesture == "LEFT_CLICK":

            if not self.left_click_active:

                self.left_click_active = True
                return "LEFT_CLICK", None

            return "NONE", None

        else:

            self.left_click_active = False

        # -------------------------
        # RIGHT CLICK
        # -------------------------
        if gesture == "RIGHT_CLICK":

            if not self.right_click_active:

                self.right_click_active = True
                return "RIGHT_CLICK", None

            return "NONE", None

        else:

            self.right_click_active = False

        # -------------------------
        # SCROLL
        # -------------------------
        if gesture == "SCROLL":

            if not self.scrolling:

                self.scroll_start_y = hand["scroll_y"]
                self.scrolling = True
                return "NONE", None

            delta = self.scroll_start_y - hand["scroll_y"]

            if delta > config.SCROLL_DISTANCE:

                self.scroll_start_y = hand["scroll_y"]
                return "SCROLL_UP", None

            elif delta < -config.SCROLL_DISTANCE:

                self.scroll_start_y = hand["scroll_y"]
                return "SCROLL_DOWN", None

            return "NONE", None

        else:

            self.scrolling = False
        
        # -------------------------
        # VOLUME
        # -------------------------
        current_time = time.time()
        if gesture == "VOLUME":

            if not self.volume_active:

                self.volume_start_y = hand["scroll_y"]
                self.volume_active = True

                return "NONE", None

            delta = self.volume_start_y - hand["scroll_y"]

            if delta > config.SCROLL_DISTANCE:

                if current_time - self.last_volume_time > 0.15:

                    self.last_volume_time = current_time
                    self.volume_start_y = hand["scroll_y"]

                    return "VOLUME_UP", None

            elif delta < -config.SCROLL_DISTANCE:

                if current_time - self.last_volume_time > 0.15:

                    self.last_volume_time = current_time
                    self.volume_start_y = hand["scroll_y"]

                    return "VOLUME_DOWN", None

            return "NONE", None

            return "NONE", None

        else:

            self.volume_active = False

        # -------------------------
        # BRIGHTNESS
        # -------------------------
        if gesture == "BRIGHTNESS":
            print("INSIDE BRIGHTNESS")

            if not self.brightness_active:

                self.brightness_start_x = hand["scroll_x"]
                self.brightness_active = True

                return "NONE", None

            delta = hand["scroll_x"] - self.brightness_start_x

            current_time = time.time()

            if delta > config.SCROLL_DISTANCE:

                if current_time - self.last_brightness_time > 0.15:

                    self.last_brightness_time = current_time
                    self.brightness_start_x = hand["scroll_x"]

                    return "BRIGHTNESS_UP", None

            elif delta < -config.SCROLL_DISTANCE:

                if current_time - self.last_brightness_time > 0.15:

                    self.last_brightness_time = current_time
                    self.brightness_start_x = hand["scroll_x"]

                    return "BRIGHTNESS_DOWN", None

            return "NONE", None

        else:

            self.brightness_active = False

        # -------------------------
        # SCREENSHOT
        # -------------------------
        if gesture == "SNIPPING":

            current_time = time.time()

            if not self.screenshot_active:

                self.screenshot_active = True
                self.screenshot_taken = False
                self.screenshot_start_time = current_time

                return "NONE", None

            elapsed = current_time - self.screenshot_start_time

            if elapsed >= self.screenshot_delay and not self.screenshot_taken:

                self.screenshot_taken = True

                return "SNIPPING", None

            return "SNIPPING_COUNTDOWN", elapsed

        else:

            self.screenshot_active = False
            self.screenshot_taken = False

        # -------------------------
        # MOVE
        # -------------------------
        if gesture == "MOVE":

            return "MOVE", (
                hand["index_x"],
                hand["index_y"]
            )

        # -------------------------
        # NONE
        # -------------------------
        return "NONE", None

    def detect(self, landmarks, frame_width, frame_height):

        # -------------------------
        # No Hand
        # -------------------------
        if landmarks is None:

            self.current_gesture = "NONE"
            self.gesture_frames = 0
            self.left_click_active = False
            self.right_click_active = False
            self.scrolling = False

            return "NONE", None

        # -------------------------
        # Extract Hand Data
        # -------------------------
        hand = self._extract_landmarks(
            landmarks,
            frame_width,
            frame_height
        )

        # -------------------------
        # Finger States
        # -------------------------
        fingers = self._get_finger_states(
            landmarks
        )
        print(fingers)

        # -------------------------
        # Distances
        # -------------------------
        distances = self._get_distances(
            hand
        )

        # -------------------------
        # Detect Gesture
        # -------------------------
        gesture = self._detect_gesture(
            fingers,
            distances
        )
        print(gesture)

        # -------------------------
        # MOVE should be instant
        # -------------------------
        if gesture == "MOVE":

            self.current_gesture = "MOVE"
            self.gesture_frames = 0

            return self._process_gesture(
                gesture,
                hand
            )

        # -------------------------
        # Confirm Other Gestures
        # -------------------------
        if not self._confirm_gesture(
            gesture
        ):

            return "NONE", None

        # -------------------------
        # Execute Gesture
        # -------------------------
        return self._process_gesture(
            gesture,
            hand
        )