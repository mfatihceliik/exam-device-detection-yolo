import cv2
from pathlib import Path
from ultralytics import YOLO

project_root = Path(__file__).resolve().parents[1]
model = YOLO(str(project_root / "models" / "best_model_7.pt"))

video_path = "video3.mp4"
cap = cv2.VideoCapture(video_path)

width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps    = int(cap.get(cv2.CAP_PROP_FPS))

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('video_3_captured_annotated.mp4', fourcc, fps, (width, height))

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)[0]

    annotated_frame = results.plot()

    out.write(annotated_frame)

    cv2.imshow('YOLO', annotated_frame)
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
out.release()
cv2.destroyAllWindows()
