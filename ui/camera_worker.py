import cv2
import time

from PySide6.QtCore import QThread, Signal
from backend.gesture_controller import GestureController


class CameraWorker(QThread):
    frame_updated = Signal(object)
    camera_error = Signal(str)

    def __init__(self, camera_index=0):
        super().__init__()

        self.camera_index = camera_index
        self.running = False
        self.camera = None
        self.controller = None

        self.target_fps = 20
        self.frame_interval = 1.0 / self.target_fps

        # Pengaturan sensitivitas PINCH
        self.pinch_threshold = 0.35

    def set_pinch_threshold(self, value):
        self.pinch_threshold = max(
            0.15,
            min(0.60, float(value))
        )

    def run(self):
        try:
            self.camera = cv2.VideoCapture(
                self.camera_index,
                cv2.CAP_DSHOW
            )

            if not self.camera.isOpened():
                self.camera.release()
                self.camera = cv2.VideoCapture(
                    self.camera_index
                )

            if not self.camera.isOpened():
                self.camera_error.emit(
                    "Kamera gagal dibuka!"
                )
                return

            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

            self.running = True

            success, frame = self.camera.read()

            if not success:
                self.camera_error.emit(
                    "Gagal mengambil frame kamera!"
                )
                return

            frame = cv2.flip(frame, 1)

            self.frame_updated.emit({
                "frame": frame,
                "gesture": "INITIALIZING",
                "mode": "PHOTO",
                "zoom": 1.0,
                "result": None
            })

            self.controller = GestureController()
            self.controller.start()

            self.controller.set_pinch_threshold(
                self.pinch_threshold
            )

            while (
                self.running
                and not self.isInterruptionRequested()
            ):
                frame_start = time.perf_counter()

                success, frame = self.camera.read()

                if not success:
                    self.camera_error.emit(
                        "Gagal mengambil frame kamera!"
                    )
                    break

                frame = cv2.flip(frame, 1)

                # Terapkan sensitivitas terbaru
                self.controller.set_pinch_threshold(
                    self.pinch_threshold
                )

                # Deteksi gesture
                landmarks, gesture = (
                    self.controller.process_frame(frame)
                )

                # Proses kontrol kamera
                frame, result = (
                    self.controller.process_controls(
                        frame,
                        landmarks,
                        gesture
                    )
                )

                # Menggambar landmark
                if landmarks is not None:
                    self.controller.hand_detector.draw_landmarks(
                        frame,
                        self.controller.hand_detector.last_landmarks
                    )

                zoom_level = (
                    self.controller.zoom_controller.zoom_level
                )

                mode = self.controller.get_mode()

                self.frame_updated.emit({
                    "frame": frame,
                    "gesture": gesture,
                    "mode": mode,
                    "zoom": zoom_level,
                    "result": result
                })

                # Menjaga target FPS kamera
                elapsed = (
                    time.perf_counter() - frame_start
                )

                remaining = self.frame_interval - elapsed

                if remaining > 0:
                    self.msleep(
                        max(1, int(remaining * 1000))
                    )

        except Exception as error:
            self.camera_error.emit(str(error))

        finally:
            if self.controller is not None:
                self.controller.stop()
                self.controller = None

            if self.camera is not None:
                self.camera.release()
                self.camera = None

            self.running = False

    def stop(self):
        self.running = False
        self.requestInterruption()