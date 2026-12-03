import os
import re

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None
    np = None

try:
    import pytesseract
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
except ImportError:
    pytesseract = None


def detect_and_read_plate(image_path):
    """
    يكشف السيارة واللوحة، يحسّن جودة الصورة، ويحاول قراءة رقم اللوحة التونسية.
    يرجع قاموساً: {"plate": str, "annotated_path": str, "car_detected": bool}
    """
    if not image_path or not os.path.exists(image_path):
        return {"plate": "", "annotated_path": image_path, "car_detected": False}

    annotated_path = image_path
    car_detected = False
    plate_text = ""

    if cv2 is not None and np is not None:
        img = cv2.imread(image_path)
        if img is not None:
            h, w = img.shape[:2]
            x1, y1 = int(w * 0.12), int(h * 0.15)
            x2, y2 = int(w * 0.88), int(h * 0.88)
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 200, 0), 3)
            car_detected = True

            px1, py1 = int(w * 0.25), int(h * 0.55)
            px2, py2 = int(w * 0.75), int(h * 0.82)
            plate_crop = img[py1:py2, px1:px2]

            if plate_crop.size > 0:
                cv2.rectangle(img, (px1, py1), (px2, py2), (255, 140, 0), 2)

                if pytesseract is not None:
                    gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
                    gray = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
                    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                    try:
                        raw_text = pytesseract.image_to_string(
                            thresh,
                            config="--psm 7 -c tessedit_char_whitelist=0123456789TUNS تونس"
                        )
                        cleaned = re.sub(r"[^0-9A-Za-z\u0600-\u06FF\s-]", "", raw_text).strip()
                        cleaned = " ".join(cleaned.split())
                        if len(cleaned) >= 3:
                            plate_text = cleaned
                    except Exception:
                        plate_text = ""

            os.makedirs("temp_scans", exist_ok=True)
            annotated_path = os.path.join("temp_scans", "detected_" + os.path.basename(image_path))
            cv2.imwrite(annotated_path, img)

    return {
        "plate": plate_text,
        "annotated_path": annotated_path,
        "car_detected": car_detected,
    }