import os
import cv2
import time
from ultralytics import YOLO
from config import Config
from email_service import EmailService  

from datetime import datetime
from app_state import AppState
from threading import Thread

class CameraHandler:
    def __init__(self, state: AppState, email_service: EmailService):
        
        self._init_model_utils()
        self._init_camera_utils()
        self._init_email_service(email_service)
        self.state:AppState = state

        self.on_new_capture_callback = None
        self.on_send_email_callback = self.state.handle_email_and_notify_gui
        self.last_saved_time = 0  
        

    def _init_model_utils(self):
        self.model = YOLO(Config.MODEL_PATH)
        self.target_classes = Config.TARGET_CLASSES
        self.conf_threshold = Config.CONFIDENCE_THRESHOLD

    def _init_camera_utils(self):
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    def _init_email_service(self, email_service):
        self.email: EmailService = email_service

    def get_frame_with_detections(self):
        ret, frame = self.cap.read()
        if not ret:
            return None, []

        results = self.model(frame)
        detections = []

        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                confidence = box.conf[0].item()

                if class_id in self.target_classes and confidence >= self.conf_threshold:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    label = result.names[class_id]
                    detections.append({
                        "label": label,
                        "confidence": confidence,
                        "bbox": (x1, y1, x2, y2)
                    })

                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(frame, f"{label}: {confidence:.2f}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # 🔽 Sadece sınav aktifse kayıt ve bildirim işlemlerini yap
        if self.state.exam_active:
            self.process_exam_logic(frame, detections)

        return frame, detections

    
    def process_exam_logic(self, frame, detections):
        if not detections or not self.state.exam_active:
            return

        # En yüksek güvenli nesneyi al
        selected = max(detections, key=lambda d: d["confidence"])
        label = selected["label"]
        conf = selected["confidence"]

        # 5 saniye kuralı
        if (time.time() - self.last_saved_time) < 5:
            return

        folder_path = Config.FOLDER_PATH
        if not folder_path or not os.path.exists(folder_path):
            self.state.log("❌ The save folder is invalid!")
            return

        # Görseli kaydet
        image_path = self.save_image(frame, label, conf, folder_path)
        self.last_saved_time = time.time()

        if image_path:
            if self.on_send_email_callback:
                self.on_send_email_callback(image_path, label, conf)

            # 👇 Email ve GUI güncellemeleri ayrı thread ile çalışacak

    def _handle_email_and_notify_gui(self, image_path, label, conf):
        def email_thread_task():
            email_success = False
            try:
                email_success = self.email.send_email(image_path, label, conf)
                self.state.log(f"✅ Email sent: {image_path}")
            except Exception as e:
                self.state.log(f"❌ Email sending failed: {e}")

            if self.on_new_capture_callback:
                self.on_new_capture_callback(
                    image_path=image_path,
                    label=label,
                    confidence=conf,
                    email_success=email_success
                )
        Thread(target=email_thread_task).start()

    def save_image(self, frame, label, confidence, folder_path):  # ✅ self eklendi
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_name = f"{label}_{confidence:.2f}_{timestamp}.jpg"
        os.makedirs(folder_path, exist_ok=True)
        image_path = os.path.join(folder_path, image_name)

        success = cv2.imwrite(image_path, frame)
        if success:
            self.state.log("✅ Image saved: {image_path}")
            return image_path
        else:
            self.state.log("❌ Image could not be saved!")
            return None

    def release(self):
        self.cap.release()
        cv2.destroyAllWindows()
