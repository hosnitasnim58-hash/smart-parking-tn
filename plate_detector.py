import os
import re
import cv2

try:
    import pytesseract
except ImportError:
    pytesseract = None


def _load_car_cascade():
    cascade_path = os.path.join(cv2.data.haarcascades, "haarcascade_car.xml")
    if os.path.exists(cascade_path):
        cascade = cv2.CascadeClassifier(cascade_path)
        if not cascade.empty():
            return cascade
    return None


def detect_car_and_plate(image_path_or_frame):
    if isinstance(image_path_or_frame, str):
        frame = cv2.imread(image_path_or_frame)
    else:
        frame = image_path_or_frame

    if frame is None:
        return {
            "car_detected": False,
            "car_box": None,
            "plate_text": "",
            "plate_crop": None,
            "annotated_frame": None,
        }

    annotated = frame.copy()
    height, width = annotated.shape[:2]
    car_cascade = _load_car_cascade()
    gray = cv2.cvtColor(annotated, cv2.COLOR_BGR2GRAY)

    car_box = None
    if car_cascade is not None:
        cars = car_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=3,
            minSize=(max(80, width // 6), max(80, height // 6)),
        )
        if len(cars) > 0:
            x, y, w, h = max(cars, key=lambda box: box[2] * box[3])
            car_box = (int(x), int(y), int(w), int(h))

    if car_box is None:
        x = int(width * 0.15)
        y = int(height * 0.20)
        w = int(width * 0.70)
        h = int(height * 0.65)
        car_box = (x, y, w, h)

    cx, cy, cw, ch = car_box
    cv2.rectangle(annotated, (cx, cy), (cx + cw, cy + ch), (0, 200, 0), 3)

    plate_y1 = cy + int(ch * 0.55)
    plate_y2 = cy + int(ch * 0.92)
    plate_x1 = cx + int(cw * 0.20)
    plate_x2 = cx + int(cw * 0.80)

    plate_crop = annotated[
        max(0, plate_y1):min(height, plate_y2),
        max(0, plate_x1):min(width, plate_x2),
    ]

    plate_text = ""
    if plate_crop is not None and plate_crop.size > 0:
        cv2.rectangle(
            annotated,
            (max(0, plate_x1), max(0, plate_y1)),
            (min(width, plate_x2), min(height, plate_y2)),
            (255, 165, 0),
            2,
        )

        plate_gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
        plate_resized = cv2.resize(
            plate_gray, None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC
        )
        plate_denoised = cv2.bilateralFilter(plate_resized, 9, 75, 75)
        _, plate_thresh = cv2.threshold(
            plate_denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )

        if pytesseract is not None:
            try:
                raw_text = pytesseract.image_to_string(
                    plate_thresh,
                    config="--psm 7 -c tessedit_char_whitelist=0123456789TUNS",
                )
                cleaned = re.sub(r"[^A-Z0-9]", "", raw_text.upper())
                if cleaned:
                    plate_text = cleaned
            except Exception:
                plate_text = ""

    return {
        "car_detected": True,
        "car_box": car_box,
        "plate_text": plate_text,
        "plate_crop": plate_crop,
        "annotated_frame": annotated,
    }
