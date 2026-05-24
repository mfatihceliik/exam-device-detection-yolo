import cv2
from pathlib import Path
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parents[2]

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cv2.namedWindow("Camera", cv2.WINDOW_NORMAL)  #  Make the window resizable
cv2.resizeWindow("Camera", 800, 600)  # Set the window size as 800x600
model = YOLO(str(PROJECT_ROOT / "models" / "best_model7.pt"))  # Load trained model

# We mention only wanted class id's.
target_classes = [0, 1, 2]  # cell phone (0), tablet (1), watch (2)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)

    # For detected every object
    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])  # class Id

            # If this class is between of selected ones
            if class_id in target_classes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                label = result.names[class_id]
                confidence = box.conf[0].item()

                # We can draw the object
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, f"{label}: {confidence:.2f}", (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    cv2.imshow("Camera", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
