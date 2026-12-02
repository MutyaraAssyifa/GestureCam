import time


class ModeController:
    def __init__(self, hold_duration=1.0, release_duration=0.3):
        self.current_mode = "PHOTO"

        self.hold_duration = hold_duration
        self.release_duration = release_duration

        self.gesture_start = None
        self.release_start = None

        self.gesture_triggered = False

    def switch_mode(self):
        if self.current_mode == "PHOTO":
            self.current_mode = "VIDEO"
        else:
            self.current_mode = "PHOTO"

        print(f"Mode berubah: {self.current_mode}")

        return self.current_mode

    def get_mode(self):
        return self.current_mode

    def update(self, gesture):
        current_time = time.time()

        # Jika One Finger terdeteksi
        if gesture == "ONE FINGER":

            self.release_start = None

            # Mulai menghitung waktu tahan
            if self.gesture_start is None:
                self.gesture_start = current_time

            # Jika ditahan selama 1 detik
            elapsed = current_time - self.gesture_start

            if elapsed >= self.hold_duration and not self.gesture_triggered:

                self.switch_mode()

                self.gesture_triggered = True

                return "SWITCHED"

            return None

        # Jika gesture dilepas atau berubah
        else:

            self.gesture_start = None

            if self.gesture_triggered:

                if self.release_start is None:
                    self.release_start = current_time

                # Gesture harus dilepas selama 0.3 detik
                if current_time - self.release_start >= self.release_duration:

                    self.gesture_triggered = False
                    self.release_start = None

            else:

                self.release_start = None

        return None