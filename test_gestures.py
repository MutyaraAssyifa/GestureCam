import cv2

from backend.hand_detector import HandDetector
from backend.gesture_recognition import recognize_gesture


detector = HandDetector()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera tidak dapat dibuka!")
    exit()

print("Gesture Tester aktif!")
print("Tekan Q untuk keluar.")

while True:
    success, frame = camera.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    landmarks = detector.detect(frame)

    gesture = "NO HAND"

    if landmarks:
        detector.draw_landmarks(frame, landmarks)

        # Mengambil 21 landmark tangan
        hand_landmarks = landmarks.landmark

        # Mengenali gesture
        gesture = recognize_gesture(hand_landmarks)

    # Panel informasi
    cv2.rectangle(frame, (10, 10), (350, 100), (30, 30, 30), -1)

    cv2.putText(
        frame,
        "GESTURE CAM",
        (25, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"Gesture: {gesture}",
        (25, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("GestureCam - Gesture Tester", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
detector.close()
cv2.destroyAllWindows()