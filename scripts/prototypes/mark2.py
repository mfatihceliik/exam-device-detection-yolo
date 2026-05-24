import cv2
import sys
from datetime import datetime
from pathlib import Path
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from exam_device_detection.alert_window import show_alert_window

CONFIDENCE_THRESHOLD = 0.85
target_classes = [0, 1, 2]  

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cv2.namedWindow("Camera", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Camera", 800, 600)

model = YOLO(str(PROJECT_ROOT / "models" / "best_model7.pt"))


def save_image(frame, label, confidence):
    output_dir = PROJECT_ROOT / "outputs" / "prototype_captures"
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_path = output_dir / f"{label}_{confidence:.2f}_{timestamp}.jpg"
    cv2.imwrite(str(image_path), frame)
    return str(image_path)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            confidence = box.conf[0].item()

            if class_id in target_classes and confidence >= CONFIDENCE_THRESHOLD:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                label = result.names[class_id]

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, f"{label}: {confidence:.2f}", (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                image_path = save_image(frame, label, confidence)
                if image_path:
                    #send_email(image_path, label, confidence)
                    show_alert_window(label, confidence, image_path)

    cv2.imshow("Camera", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
