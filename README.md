# AI-Powered Exam Device Detection

Real-time computer vision prototype for detecting unauthorized electronic devices during exams. The system monitors a webcam feed, detects smartphones, smartwatches, and tablets with a custom YOLO model, saves evidence images during active exam sessions, triggers alerts, and can send email/PDF reports to exam staff.

## Key Features

- Real-time object detection with Ultralytics YOLO and OpenCV
- Custom detector for `Smartphone`, `Smartwatch`, and `Tablet`
- Tkinter desktop GUI for live monitoring and exam session control
- Confidence-based filtering for high-certainty detections
- Evidence image capture with timestamped filenames
- Alert popup and detection counter during active exams
- Email notification support via SMTP environment variables
- PDF report generation for exam monitoring sessions

## Model Performance

Best validation experiment reached approximately:

- `mAP@0.5`: 81.6%
- `mAP@0.5:0.95`: 51.4%
- Precision: 81.4%
- Recall: 72.8%

The final application uses a confidence threshold of `0.85` for device alerts.

## Dataset

The training dataset was prepared in YOLO format with three classes:

```yaml
names: ["Smartphone", "Smartwatch", "Tablet"]
```

The full raw image dataset and generated training outputs are intentionally excluded from Git because of size and privacy constraints. Label metadata is kept where practical, while large image/model experiment artifacts should be stored externally or with Git LFS if needed.

## Repository Layout

```text
assets/                  Placeholder images and UI assets
data/yolo_dataset/       YOLO dataset metadata and labels
models/                  Final detector weights used by the app
scripts/                 Training and offline inference utilities
scripts/prototypes/      Early experimental scripts
src/exam_device_detection/
                         Desktop app, camera pipeline, alerts, and reports
```

## Installation

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Running the App

```bash
python run_app.py
```

Before enabling email notifications, create a local `.env` file with SMTP settings. Do not commit secrets.

## Main Files

- `run_app.py`: application launcher
- `src/exam_device_detection/main.py`: application entry point
- `src/exam_device_detection/app_gui.py`: Tkinter interface and exam controls
- `src/exam_device_detection/camera_handler.py`: webcam inference and detection pipeline
- `src/exam_device_detection/app_state.py`: exam session state, counters, and report flow
- `src/exam_device_detection/email_service.py`: email notifications and PDF report generation
- `scripts/train.py`: YOLO training configuration
- `models/best_model7.pt`: final detector weights used by the application
