import cv2


class ZoomController:
    def __init__(self, min_zoom=1.0, max_zoom=3.0, sensitivity=3.0):
        self.min_zoom = min_zoom
        self.max_zoom = max_zoom
        self.sensitivity = sensitivity

        self.zoom_level = 1.0
        self.previous_pinch_y = None

    def reset_zoom(self):
        self.zoom_level = 1.0
        self.previous_pinch_y = None

    def update(self, frame, landmarks, gesture):
        height, width = frame.shape[:2]

        if gesture == "OPEN PALM":
            self.reset_zoom()

        elif gesture == "PINCH" and landmarks is not None:
            thumb = landmarks[4]
            index = landmarks[8]

            pinch_center_y = (thumb.y + index.y) / 2

            if self.previous_pinch_y is not None:
                movement = self.previous_pinch_y - pinch_center_y

                if abs(movement) > 0.003:
                    zoom_change = movement * self.sensitivity
                    zoom_change = max(-0.03, min(zoom_change, 0.03))

                    self.zoom_level += zoom_change

                    self.zoom_level = max(
                        self.min_zoom,
                        min(self.zoom_level, self.max_zoom)
                    )

            self.previous_pinch_y = pinch_center_y

        else:
            # Reset posisi pinch, bukan nilai zoom
            self.previous_pinch_y = None

        if self.zoom_level <= 1.0:
            return frame

        crop_width = int(width / self.zoom_level)
        crop_height = int(height / self.zoom_level)

        center_x = width // 2
        center_y = height // 2

        x1 = center_x - crop_width // 2
        y1 = center_y - crop_height // 2

        x2 = x1 + crop_width
        y2 = y1 + crop_height

        cropped = frame[y1:y2, x1:x2]

        zoomed_frame = cv2.resize(
            cropped,
            (width, height),
            interpolation=cv2.INTER_LINEAR
        )

        return zoomed_frame