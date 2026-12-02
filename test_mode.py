import cv2

from backend.hand_detector import HandDetector
from backend.gesture_recognition import recognize_gesture
from backend.mode_controller import ModeController


detector = HandDetector()
mode_controller = ModeController()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Kamera gagal dibuka!")
    exit()

print("GestureCam Mode Test")
print("ONE FINGER = Ganti mode")
print("Q = Keluar")

while True:
    success, frame = camera.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    landmarks = detector.detect(frame)

    gesture = "NO HAND"

    if landmarks:
        detector.draw_landmarks(frame, landmarks)
        gesture = recognize_gesture(landmarks.landmark)

    mode_controller.update(gesture)

    mode = mode_controller.get_mode()

    # Warna status mode
    if mode == "PHOTO":
        mode_color = (255, 200, 0)
    else:
        mode_color = (0, 0, 255)

    cv2.rectangle(frame, (0, 0), (frame.shape[1], 70), (30, 30, 30), -1)

    cv2.putText(
        frame,
        f"MODE: {mode}",
        (20, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        mode_color,
        2
    )

    cv2.putText(
        frame,
        f"Gesture: {gesture}",
        (20, frame.shape[0] - 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("GestureCam - Mode Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
detector.close()
cv2.destroyAllWindows()