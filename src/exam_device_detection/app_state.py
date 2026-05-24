from PIL import Image
from datetime import datetime, timedelta
from threading import Thread
import os

from .config import Config
from .email_service import EmailService

class AppState:
    def __init__(self, email_service):

        self.email_service: EmailService = email_service

        self.detection_counter = 0
        self.exam_active = False
        self.exam_date = None,
        self.exam_minute = 0
        self.start_time = None
        self.countdown_active = False
        self.countdown_seconds = None
        self.log_message = None

        # Camera Handler
        self.last_saved_time = 0

        # CALLBACKS
        self.last_image_callback = None
        self.detection_count_callback = None
        self.log_callback = None
        self.on_exam_started_callback = None
        self.on_exam_finished_callback = None
        self.on_email_send_callback = self.handle_email_and_notify_gui
        self.on_new_capture_callback = None

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_message = f"[{timestamp}] => {message}"
        if self.log_callback:
            self.log_callback(full_message)  # UI'ya gönder
    
    def increment_detection(self):
        self.detection_counter += 1
        if self.detection_count_callback:
            self.detection_count_callback()
            
    
    def reset_states(self):
        self.detection_counter = 0
        Config.set_current_exam_path(None)
        self.countdown_active = False
        self.exam_active = False
        self.exam_minute = 0
        self.countdown_seconds = None

    def set_placeholder_image(self, image_path = None):
        if image_path == None:
            image_path = Config.NO_IMAGE_PATH 
        try:
            img = Image.open(image_path)
            img = img.resize((320, 180))
        except Exception as e:
            print("Error loading placeholder image: ", e)
        if self.last_image_callback:
            self.last_image_callback(img)


    #### EXAM ####

    def start_exam(self, exam_name, exam_duration, exam_date):
        if not exam_name:
            self.log("Please enter a valid exam name!")
            return False
        if not isinstance(exam_duration, int) or exam_duration <= 0:
            self.log("Please enter a valid time!")
            return False

        Config.set_exam_name(exam_name)
        self.exam_minute = exam_duration
        self.exam_start_time = datetime.now()
        self.exam_date = datetime.now()
        self.exam_active = True

        date_str = exam_date.strftime("%Y-%m-%d")
        folder_name = f"{Config.EXAM_NAME}_{date_str}"

        path = os.path.join(Config.ROOT_FOLDER_PATH, folder_name)
        Config.set_current_exam_path(path)
        Config.set_folder_name(folder_name)
        Config.set_folder_path(path)
        os.makedirs(Config.CURRENT_EXAM_PATH, exist_ok=True)

        self.log(f"The exam has started: {folder_name} Duration: {exam_duration} minute")

        self.countdown_active = True
        self.countdown_active = exam_duration * 60
        self.detection_counter = 0

        self.set_placeholder_image()

        # GUI'de bazı görsel güncellemeleri tetiklemek için
        if self.on_exam_started_callback:
            self.on_exam_started_callback(folder_name)

        return True
    
    def finish_exam(self, reason=""):
        if not self.exam_active:
            return
        self.exam_active = False

        folder_name = os.path.basename(Config.CURRENT_EXAM_PATH)
        self.log(f"The exam has finished. Reason: {reason} — {folder_name}")

        if self.on_exam_finished_callback:
            self.on_exam_finished_callback()

    def tick_timer(self):
        """
        Bu fonksiyon her saniye çağrılacak. Geriye kalan süreyi hesaplar.
        True dönerse: hâlâ zaman var.
        False dönerse: sınav süresi bitmiştir.
        """
        if not self.exam_active or self.exam_start_time is None:
            return False
        elapsed = (datetime.now() - self.exam_start_time).total_seconds()
        remaining = self.exam_minute * 60 - elapsed
        return remaining > 0, int(remaining)
    
    def cancel_exam(self):
        if not self.exam_active:
            self.log("No active exam to cancel.")
            return

        self.exam_active = False
        self.log("The exam has been cancelled.")

        if self.on_exam_finished:
            self.on_exam_finished()


    #### FOLDER OPERATIONS ####
        
    def open_exams_folder(self):
        exams_path = os.path.abspath(Config.ROOT_FOLDER_PATH)
        if os.path.exists(exams_path):
            os.startfile(exams_path)  # Windows'ta klasörü açar
            self.log(f"Exams folder opened: {exams_path}")
        else:
            self.log("Exams folder not found.")
        
    def find_last_image_in_folder(self, folder_path):
        if not os.path.isdir(folder_path):
            return None
        images = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        if not images:
            return None
        images.sort(key=lambda x: os.path.getmtime(os.path.join(folder_path, x)), reverse=True)
        return os.path.join(folder_path, images[0])


    #### EMAIL PART ####

    def handle_email_and_notify_gui(self, image_path, label, conf):
        Thread(
            target=self._send_and_notify,
            args=(image_path, label, conf),
            daemon=True
        ).start()


    def _send_and_notify(self, image_path, label, conf):
        email_success = False
        try:
            email_success = self.email_service.send_email(image_path, label, conf)
            self.log(f"✅ Email sent: {image_path}")
        except Exception as e:
            self.log(f"❌ Email sending failed: {e}")

        if self.on_new_capture_callback:
            self.on_new_capture_callback(
                image_path=image_path,
                label=label,
                confidence=conf,
                email_success=email_success
            )

    #### REPORT PART ####
    def send_exam_report(self):
        try:
            folder_path = Config.CURRENT_EXAM_PATH
            if not folder_path or not os.path.exists(folder_path):
                self.log("❌ There is no valid folder for report submission.")
                return

            exam_duration = self.exam_minute
            exam_start_date = self.exam_date

            exam_end_date = exam_start_date + timedelta(minutes=exam_duration)
            report_path = self.email_service.generate_exam_report(folder_path, self.detection_counter, exam_duration, exam_start_date, exam_end_date)

            if report_path and os.path.exists(report_path):
                self.log(f"✅ The PDF report has been successfully created and is ready to be sent: {report_path}")
                success = self.email_service.send_report(
                    folder_path,
                    exam_start_date,
                    report_path
                )

                if success:
                    self.log("✅ PDF raporu e-posta ile başarıyla gönderildi.")
                else:
                    self.log("❌ PDF oluşturuldu ancak e-posta gönderilemedi.")
            else:
                self.log("❌ The report could not be generated, the file may not have been created.")

        except Exception as e:
            self.log(f"❌ Report could not be sent due to error: {str(e)}")
