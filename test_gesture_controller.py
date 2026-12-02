import cv2

from backend.camera_controller import CameraController
from backend.gesture_controller import GestureController


# =========================
# INITIALIZATION
# =========================

camera = CameraController()
controller = GestureController()


# =========================
# MAIN PROGRAM
# =========================

if camera.open_camera():
    controller.start()

    while True:
        success, frame = camera.read_frame()

        if not success:
            print("Gagal mengambil frame!")
            break

        # Mirror camera
        frame = cv2.flip(frame, 1)

        # Detect gesture
        landmarks, gesture = controller.process_frame(frame)

        # Process camera controls
        frame, result = controller.process_controls(
            frame,
            landmarks,
            gesture
        )

        # Draw hand landmarks
        if landmarks is not None:
            controller.hand_detector.draw_landmarks(
                frame,
                controller.hand_detector.last_landmarks
            )

        # =========================
        # CAMERA INFORMATION
        # =========================

        # Gesture
        cv2.putText(
            frame,
            f"Gesture : {gesture}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        # Mode
        cv2.putText(
            frame,
            f"Mode    : {controller.get_mode()}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2
        )

        # Zoom
        zoom_level = controller.zoom_controller.zoom_level

        cv2.putText(
            frame,
            f"Zoom    : {zoom_level:.1f}x",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 165, 255),
            2
        )

        # Status
        if result is not None:
            cv2.putText(
                frame,
                f"Status  : {result}",
                (20, 160),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

        # =========================
        # DISPLAY CAMERA
        # =========================

        cv2.imshow("GestureCam - Controller Test", frame)

        # Exit
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break


# =========================
# CLEANUP
# =========================

try:
    controller.stop()

finally:
    camera.release_camera()
    cv2.destroyAllWindows()
