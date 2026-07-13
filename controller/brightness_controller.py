import screen_brightness_control as sbc

class BrightnessController:

    def brightness_up(self, step=5):

        current = sbc.get_brightness(display=0)[0]

        sbc.set_brightness(
            min(current + step, 100),
            display=0
        )

    def brightness_down(self, step=5):

        current = sbc.get_brightness(display=0)[0]

        sbc.set_brightness(
            max(current - step, 0),
            display=0
        )