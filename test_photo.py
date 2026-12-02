import cv2

from backend.hand_detector import HandDetector
from backend.gesture_recognition import recognize_gesture
from backend.photo_controller import PhotoController


detector = HandDetector()
photo_controller = PhotoController()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Kamera gagal dibuka!")
    exit()

print("GestureCam Photo Test")
print("PEACE = Ambil foto")
print("THUMBS DOWN = Batalkan countdown")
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

    # Menjalankan sistem foto
    photo_status = photo_controller.update(frame, gesture)

    # Tampilan countdown
    if isinstance(photo_status, int):
        cv2.putText(
            frame,
            str(photo_status),
            (frame.shape[1] // 2 - 40, frame.shape[0] // 2),
            cv2.FONT_HERSHEY_SIMPLEX,
            3,
            (0, 255, 255),
            5
        )

    elif photo_status == "CAPTURED":
        cv2.putText(
            frame,
            "PHOTO CAPTURED!",
            (50, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            3
        )

    elif photo_status == "CANCELLED":
        cv2.putText(
            frame,
            "COUNTDOWN CANCELLED",
            (50, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

    cv2.putText(
        frame,
        f"Gesture: {gesture}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.imshow("GestureCam - Photo Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
detector.close()
cv2.destroyAllWindows()