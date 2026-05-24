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

## Installation

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Running the App

```bash
python main.py
```

Before enabling email notifications, create a local `.env` file with SMTP settings. Do not commit secrets.

## Main Files

- `main.py`: application entry point
- `app_gui.py`: Tkinter interface and exam controls
- `camera_handler.py`: webcam inference and detection pipeline
- `app_state.py`: exam session state, counters, and report flow
- `email_service.py`: email notifications and PDF report generation
- `train.py`: YOLO training configuration
- `best_model7.pt`: final detector weights used by the application
