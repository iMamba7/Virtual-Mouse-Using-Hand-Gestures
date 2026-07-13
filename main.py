import cv2
import config
import time

from welcome import WelcomeWindow
from hand_tracking.hand_tracker import HandTracker
from geastures.geasuter_detector import GestureDetector
from controller.mouse_controller import MouseController
from controller.volumn_controller import VolumeController
from controller.brightness_controller import BrightnessController
from controller.screenshot_controller import ScreenshotController


def main():

    # -----------------------------
    # Camera
    # -----------------------------
    cap = cv2.VideoCapture(0)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)

    # -----------------------------
    # Initialize Classes
    # -----------------------------
    tracker = HandTracker()
    detector = GestureDetector()
    mouse = MouseController()
    volume = VolumeController()
    prev_time = time.time()
    brightness = BrightnessController()
    screenshot = ScreenshotController()

    while True:

        success, frame = cap.read()

        if not success:
            break

        # Mirror image
        frame = cv2.flip(frame, 1)

        # Detect Hands
        frame, results = tracker.findHands(frame)

        # Draw Landmarks
        frame = tracker.drawHands(frame, results)

        h, w, _ = frame.shape

        # Active Area
        cv2.rectangle(
            frame,
            (config.FRAME_REDUCTION, config.FRAME_REDUCTION),
            (w - config.FRAME_REDUCTION, h - config.FRAME_REDUCTION),
            (255, 0, 255),
            2
        )
        gesture = "NONE"

        if results.multi_hand_landmarks:

            hand = results.multi_hand_landmarks[0]

            # Detect Gesture
            gesture, data = detector.detect(
                hand,
                w,
                h
            )
            #print(gesture)
            # Execute Action
            if gesture == "MOVE":

                x, y = data

                mouse.move(
                    x,
                    y,
                    w,
                    h
                )

            elif gesture == "LEFT_CLICK":
               # print("MAIN LEFT CLICK")
                mouse.leftClick()

            elif gesture == "RIGHT_CLICK":
               # print("\n========== MAIN RIGHT CLICK ==========")
                mouse.rightClick()

            elif gesture == "SCROLL_UP":

                mouse.scroll(
                    config.SCROLL_SPEED
                )

            elif gesture == "SCROLL_DOWN":

                mouse.scroll(
                    -config.SCROLL_SPEED
                )
            
            elif gesture == "VOLUME_UP":

                volume.volume_up()

            elif gesture == "VOLUME_DOWN":

                volume.volume_down()
            
            elif gesture == "BRIGHTNESS_UP":

                brightness.brightness_up()

            elif gesture == "BRIGHTNESS_DOWN":

                brightness.brightness_down()
            
            elif gesture == "SNIPPING":

               # print("OPENING SNIPPING TOOL")

                screenshot.open_snipping_tool()
            
            elif gesture == "SNIPPING_COUNTDOWN":

                pass

               # print("COUNTDOWN:", round(data, 1))

        # Show Current Gesture
        cv2.putText(
            frame,
            f"Gesture : {gesture}",
            (10, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        # Exit Instruction
        cv2.putText(
            frame,
            "Press ESC or Q to Exit",
            (10, h - 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )

        # Gesture Tip
        cv2.putText(
            frame,
            "Tip: Hold each gesture for 1-2 seconds for better accuracy.",
            (10, h - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 255),
            2
        )

        current_time = time.time()
        fps = 1 / (current_time - prev_time) if prev_time else 0
        prev_time = current_time

        cv2.putText(
            frame,
            f"FPS: {int(fps)}",
            (10, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 0),
            2
        )

        # -------------------------
        # SNIPPING COUNTDOWN
        # -------------------------
        if gesture == "SNIPPING_COUNTDOWN":

            remaining = max(
                1,
                int(detector.screenshot_delay - data + 1)
            )

            # Background
            cv2.rectangle(
                frame,
                (170, 120),
                (470, 320),
                (40, 40, 40),
                -1
            )

            # Border
            cv2.rectangle(
                frame,
                (170, 120),
                (470, 320),
                (0, 255, 255),
                3
            )

            # Title
            cv2.putText(
                frame,
                "Snipping Tool",
                (200, 170),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255),
                2
            )

            # Countdown
            cv2.putText(
                frame,
                str(remaining),
                (285, 275),
                cv2.FONT_HERSHEY_DUPLEX,
                3,
                (0, 255, 255),
                5
            )

        cv2.imshow("Virtual Mouse", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q") or key == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":

    welcome = WelcomeWindow()

    if welcome.show():

        main()