import cv2

from backend.hand_detector import HandDetector
from backend.gesture_recognition import recognize_gesture
from backend.zoom_controller import ZoomController


detector = HandDetector()
zoom_controller = ZoomController()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera tidak dapat dibuka!")
    exit()

print("GestureCam Zoom Test")
print("PINCH: Gerakkan tangan ke atas/bawah untuk zoom")
print("OPEN PALM: Reset zoom")
print("Tekan Q untuk keluar")

while True:
    success, frame = camera.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    landmarks = detector.detect(frame)

    gesture = "NO HAND"

    if landmarks:
        hand_landmarks = landmarks.landmark
        gesture = recognize_gesture(hand_landmarks)

    # Mengatur zoom
    frame = zoom_controller.update(
        frame,
        landmarks.landmark if landmarks else None,
        gesture
    )

    # Informasi zoom
    cv2.putText(
        frame,
        f"Gesture: {gesture}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        f"Zoom: {zoom_controller.zoom_level:.1f}x",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("GestureCam - Zoom Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
detector.close()
cv2.destroyAllWindows()