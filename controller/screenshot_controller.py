import pyautogui
import threading
import time


class ScreenshotController:

    def open_snipping_tool(self):

        threading.Thread(
            target=self._open,
            daemon=True
        ).start()

    def _open(self):

        time.sleep(0.3)

        pyautogui.hotkey("win", "shift", "s")