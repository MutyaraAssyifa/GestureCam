import math


def recognize_gesture(landmarks, pinch_threshold=0.35):
    """
    Mengenali gesture tangan berdasarkan 21 landmark MediaPipe.
    
    pinch_threshold:
    Mengatur sensitivitas deteksi PINCH.
    Semakin besar nilainya, semakin mudah PINCH terdeteksi.
    """

    # LANDMARK JARI
    thumb_tip = landmarks[4]
    thumb_ip = landmarks[3]

    index_tip = landmarks[8]
    index_pip = landmarks[6]

    middle_tip = landmarks[12]
    middle_pip = landmarks[10]

    ring_tip = landmarks[16]
    ring_pip = landmarks[14]

    pinky_tip = landmarks[20]
    pinky_pip = landmarks[18]

    # STATUS JARI
    index_up = index_tip.y < index_pip.y
    middle_up = middle_tip.y < middle_pip.y
    ring_up = ring_tip.y < ring_pip.y
    pinky_up = pinky_tip.y < pinky_pip.y

    # MENGHITUNG JARAK PINCH
    pinch_distance = math.sqrt(
        (thumb_tip.x - index_tip.x) ** 2 +
        (thumb_tip.y - index_tip.y) ** 2
    )

    palm_width = math.sqrt(
        (landmarks[5].x - landmarks[17].x) ** 2 +
        (landmarks[5].y - landmarks[17].y) ** 2
    )

    pinch_ratio = (
        pinch_distance / palm_width
        if palm_width > 0
        else 1
    )

    # DETEKSI JEMPOL
    thumb_distance = math.sqrt(
        (thumb_tip.x - landmarks[5].x) ** 2 +
        (thumb_tip.y - landmarks[5].y) ** 2
    )

    thumb_extended = (
        thumb_distance / palm_width > 0.35
        if palm_width > 0
        else False
    )

    # 1. PINCH
    if pinch_ratio < pinch_threshold:
        return "PINCH"

    # 2. LOVE
    if (
        index_up
        and pinky_up
        and not middle_up
        and not ring_up
        and thumb_extended
    ):
        return "LOVE"

    # 3. OPEN PALM
    if (
        index_up
        and middle_up
        and ring_up
        and pinky_up
    ):
        return "OPEN PALM"

    # 4. PEACE
    if (
        index_up
        and middle_up
        and not ring_up
        and not pinky_up
    ):
        return "PEACE"

    # 5. ONE FINGER
    if (
        index_up
        and not middle_up
        and not ring_up
        and not pinky_up
    ):
        return "ONE FINGER"

    # 6. THUMBS DOWN
    if (
        thumb_tip.y > thumb_ip.y
        and not index_up
        and not middle_up
        and not ring_up
        and not pinky_up
    ):
        return "THUMBS DOWN"

    # 7. FIST
    if (
        not index_up
        and not middle_up
        and not ring_up
        and not pinky_up
        and pinch_ratio >= pinch_threshold
    ):
        return "FIST"

    return "UNKNOWN"