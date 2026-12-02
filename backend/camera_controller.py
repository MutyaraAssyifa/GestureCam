import cv2


class CameraController:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.camera = None
        self.is_open = False

    def open_camera(self):
        self.camera = cv2.VideoCapture(self.camera_index)

        if not self.camera.isOpened():
            print("Kamera gagal dibuka!")
            self.is_open = False
            return False

        self.is_open = True
        print("Kamera berhasil dibuka!")
        return True

    def read_frame(self):
        if not self.is_open or self.camera is None:
            return False, None

        success, frame = self.camera.read()

        if not success:
            return False, None

        return True, frame

    def release_camera(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None

        self.is_open = False
        print("Kamera berhasil ditutup!")

    def get_status(self):
        return self.is_open