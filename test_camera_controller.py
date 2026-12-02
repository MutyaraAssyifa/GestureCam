import cv2
from backend.camera_controller import CameraController


camera = CameraController()

if camera.open_camera():

    while True:
        success, frame = camera.read_frame()

        if not success:
            print("Gagal mengambil frame!")
            break

        cv2.imshow("GestureCam - Camera Test", frame)

        # Tekan Q untuk keluar
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release_camera()
    cv2.destroyAllWindows()