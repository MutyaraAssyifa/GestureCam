import cv2
from backend.hand_detector import HandDetector


detector = HandDetector()

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera tidak dapat dibuka!")
    exit()

print("Kamera aktif. Tekan Q untuk keluar.")

while True:
    success, frame = camera.read()

    if not success:
        print("Gagal membaca frame kamera.")
        break

    frame = cv2.flip(frame, 1)

    landmarks = detector.detect(frame)

    if landmarks:
        detector.draw_landmarks(frame, landmarks)
        cv2.putText(
            frame,
            "HAND DETECTED",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )
    else:
        cv2.putText(
            frame,
            "NO HAND DETECTED",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255),
            2
        )

    cv2.imshow("GestureCam - Hand Detector Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
detector.close()
cv2.destroyAllWindows()