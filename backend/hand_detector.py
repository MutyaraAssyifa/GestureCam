import cv2
import mediapipe as mp


class HandDetector:
    def __init__(
        self,
        max_hands=1,
        detection_confidence=0.5,
        tracking_confidence=0.5
    ):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            model_complexity=0,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )

        self.last_landmarks = None

    def detect(self, frame):
        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        rgb_frame.flags.writeable = False
        results = self.hands.process(rgb_frame)

        self.last_landmarks = None

        if results.multi_hand_landmarks:
            self.last_landmarks = results.multi_hand_landmarks[0]

        return self.last_landmarks

    def draw_landmarks(self, frame, landmarks):
        if landmarks is not None:
            self.mp_draw.draw_landmarks(
                frame,
                landmarks,
                self.mp_hands.HAND_CONNECTIONS
            )

        return frame

    def close(self):
        self.hands.close()