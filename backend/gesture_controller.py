from backend.hand_detector import HandDetector
from backend.gesture_recognition import recognize_gesture
from backend.mode_controller import ModeController
from backend.zoom_controller import ZoomController
from backend.photo_controller import PhotoController
from backend.video_controller import VideoController


class GestureController:
    def __init__(self):
        self.hand_detector = HandDetector()
        self.mode_controller = ModeController()
        self.zoom_controller = ZoomController()
        self.photo_controller = PhotoController()
        self.video_controller = VideoController()

        self.current_gesture = "UNKNOWN"
        self.previous_gesture = "UNKNOWN"
        self.is_running = False

        # Sensitivitas PINCH
        self.pinch_threshold = 0.35

        print("GestureController berhasil dibuat!")

    def set_pinch_threshold(self, value):
        self.pinch_threshold = max(0.15, min(0.60, float(value)))
        print(f"Sensitivitas PINCH: {self.pinch_threshold:.2f}")

    def process_frame(self, frame):
        landmarks = self.hand_detector.detect(frame)

        if landmarks is not None:
            landmark_list = landmarks.landmark

            gesture = recognize_gesture(
                landmark_list,
                pinch_threshold=self.pinch_threshold
            )

            self.update_gesture(gesture)

            # Mode tidak dapat berubah ketika video sedang direkam
            if not self.video_controller.is_recording:
                mode_event = self.mode_controller.update(gesture)
            else:
                mode_event = None

            if mode_event == "SWITCHED":
                print(f"Mode sekarang: {self.get_mode()}")

            return landmark_list, gesture

        self.update_gesture("UNKNOWN")
        self.mode_controller.update("UNKNOWN")

        return None, "UNKNOWN"

    def apply_zoom(self, frame, landmarks, gesture):
        frame = self.zoom_controller.update(
            frame,
            landmarks,
            gesture
        )

        return frame

    def handle_photo(self, frame, gesture):
        if self.get_mode() != "PHOTO":
            return None

        result = self.photo_controller.update(frame, gesture)

        return result

    def handle_video(self, frame, gesture):
        if self.get_mode() != "VIDEO":
            return None

        result = self.video_controller.update(frame, gesture)

        return result

    def process_controls(self, frame, landmarks, gesture):
        frame = self.apply_zoom(frame, landmarks, gesture)

        if self.get_mode() == "PHOTO":
            result = self.handle_photo(frame, gesture)

        elif self.get_mode() == "VIDEO":
            result = self.handle_video(frame, gesture)

        else:
            result = None

        return frame, result

    def record_video_frame(self, frame):
        if self.video_controller.is_recording:
            self.video_controller.record_frame(frame)

    def update_gesture(self, gesture):
        self.previous_gesture = self.current_gesture
        self.current_gesture = gesture

    def get_gesture(self):
        return self.current_gesture

    def start(self):
        self.is_running = True
        print("GestureCam dimulai!")

    def stop(self):
        if self.video_controller.is_recording:
            self.video_controller.stop_recording()

        self.hand_detector.close()

        self.is_running = False
        self.current_gesture = "UNKNOWN"
        self.previous_gesture = "UNKNOWN"

        print("GestureCam dihentikan!")

    def get_mode(self):
        return self.mode_controller.get_mode()