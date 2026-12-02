import cv2
import os
import time
from datetime import datetime


class PhotoController:
    def __init__(self, save_folder="captured_photos", countdown=3, cooldown=2):
        self.save_folder = save_folder
        self.countdown_duration = countdown
        self.cooldown_duration = cooldown

        self.countdown_start = None
        self.cooldown_start = None
        self.is_countdown = False

        os.makedirs(self.save_folder, exist_ok=True)

    def start_countdown(self):
        if self.is_countdown:
            return

        if self.cooldown_start is not None:
            elapsed = time.time() - self.cooldown_start

            if elapsed < self.cooldown_duration:
                return

        self.countdown_start = time.time()
        self.is_countdown = True

    def cancel_countdown(self):
        self.countdown_start = None
        self.is_countdown = False

    def get_countdown(self):
        if not self.is_countdown:
            return None

        elapsed = time.time() - self.countdown_start
        remaining = self.countdown_duration - elapsed

        if remaining <= 0:
            return 0

        return int(remaining) + 1

    def capture_photo(self, frame):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        filename = f"photo_{timestamp}.jpg"
        filepath = os.path.join(self.save_folder, filename)

        success = cv2.imwrite(filepath, frame)

        if success:
            print(f"Foto berhasil disimpan: {filepath}")
            self.cooldown_start = time.time()

        self.cancel_countdown()

        return success

    def update(self, frame, gesture):
        # Gesture PEACE memulai countdown
        if gesture == "PEACE" and not self.is_countdown:
            self.start_countdown()

        # THUMBS DOWN membatalkan countdown
        elif gesture == "THUMBS DOWN" and self.is_countdown:
            self.cancel_countdown()
            return "CANCELLED"

        if self.is_countdown:
            countdown = self.get_countdown()

            if countdown == 0:
                self.capture_photo(frame)
                return "CAPTURED"

            return countdown

        return None