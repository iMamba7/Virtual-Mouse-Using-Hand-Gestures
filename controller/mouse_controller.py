import pyautogui
import config

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False

class MouseController:

    def __init__(self):

        self.screen_width, self.screen_height = pyautogui.size()

        self.prev_x = 0
        self.prev_y = 0

    def _map_to_screen(self, x, y, frame_width, frame_height):

        mouse_x = (
            (x - config.FRAME_REDUCTION)
            * self.screen_width
            / (frame_width - 2 * config.FRAME_REDUCTION)
        )

        mouse_y = (
            (y - config.FRAME_REDUCTION)
            * self.screen_height
            / (frame_height - 2 * config.FRAME_REDUCTION)
        )

        mouse_x = max(0, min(mouse_x, self.screen_width))
        mouse_y = max(0, min(mouse_y, self.screen_height))

        return mouse_x, mouse_y
    
    def _smooth_cursor(self, mouse_x, mouse_y):

        movement = (
            (mouse_x - self.prev_x) ** 2 +
            (mouse_y - self.prev_y) ** 2
        ) ** 0.5

        if movement < 20:
            smooth = 7

        elif movement < 80:
            smooth = 5

        else:
            # Almost no smoothing for large movement
            smooth = 1.3

        curr_x = self.prev_x + (
            mouse_x - self.prev_x
        ) / smooth

        curr_y = self.prev_y + (
            mouse_y - self.prev_y
        ) / smooth

        return curr_x, curr_y
    
    def _move_cursor(self, curr_x, curr_y):

        if (
            abs(curr_x - self.prev_x) > config.CURSOR_DEADZONE
            or
            abs(curr_y - self.prev_y) > config.CURSOR_DEADZONE
        ):

            pyautogui.moveTo(
                curr_x,
                curr_y,
                _pause=False
            )

        self.prev_x = curr_x
        self.prev_y = curr_y

    def move(self, x, y, frame_width, frame_height):
         
        mouse_x, mouse_y = self._map_to_screen(
            x,
            y,
            frame_width,
            frame_height
        )

        curr_x, curr_y = self._smooth_cursor(
            mouse_x,
            mouse_y
        )

        self._move_cursor(
            curr_x,
            curr_y
        )

    def leftClick(self):
        pyautogui.click()

    def rightClick(self):
        pyautogui.rightClick()

    def scroll(self, amount):
        pyautogui.scroll(amount)