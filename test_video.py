import cv2

from backend.hand_detector import HandDetector
from backend.gesture_recognition import recognize_gesture
from backend.video_controller import VideoController


detector = HandDetector()
video_controller = VideoController()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Kamera gagal dibuka!")
    exit()

print("GestureCam Video Test")
print("LOVE = Mulai countdown rekaman")
print("FIST = Stop rekaman")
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

    video_status = video_controller.update(frame, gesture)

    # Tampilan countdown
    if isinstance(video_status, int):
        cv2.putText(
            frame,
            str(video_status),
            (frame.shape[1] // 2 - 40, frame.shape[0] // 2),
            cv2.FONT_HERSHEY_SIMPLEX,
            3,
            (0, 255, 255),
            5
        )

    # Status recording
    elif video_status == "RECORDING":
        cv2.putText(
            frame,
            "REC",
            (50, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (0, 0, 255),
            3
        )

    elif video_status == "STOPPED":
        cv2.putText(
            frame,
            "RECORDING STOPPED",
            (50, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

    elif video_status == "CANCELLED":
        cv2.putText(
            frame,
            "COUNTDOWN CANCELLED",
            (50, 100),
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

    cv2.imshow("GestureCam - Video Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


# Jika keluar saat sedang merekam, video tetap disimpan
if video_controller.is_recording:
    video_controller.stop_recording()

camera.release()
detector.close()
cv2.destroyAllWindows()