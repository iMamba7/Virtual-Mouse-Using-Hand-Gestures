import keyboard


class VolumeController:

    def volume_up(self):

        keyboard.send("volume up")

    def volume_down(self):

        keyboard.send("volume down")