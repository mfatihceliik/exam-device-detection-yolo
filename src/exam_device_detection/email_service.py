# email_service.py
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from dotenv import load_dotenv
from fpdf import FPDF

load_dotenv()

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER_GMAIL")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.sender_email = os.getenv("EMAIL_ADDRESS_GMAIL")
        self.password = os.getenv("EMAIL_PASSWORD_GMAIL")
        self.receiver_email = os.getenv("RECEIVER_EMAIL")

    def send_email(self, image_path, label, confidence):
        if not image_path or not os.path.exists(image_path):
            print("❌ No image to send. Skipping email.")
            return False

        subject = f"Object Detected: {label}"
        body = (
            f"An object has been detected by your system.\n\n"
            f"Label: {label}\n"
            f"Confidence: {confidence:.2f}\n"
            f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"Please find the attached image.\n\n"
            f"Regards,\nSmart Detection System"
        )

        return self._send_with_attachment(subject, body, image_path)

    def send_report(self, folder_path, exam_start_date, report_path):
        if not os.path.exists(report_path):
            print("❌ No report found to send.")
            return False

        subject = f"{folder_path} Exam Monitoring PDF Report"
        body = (
            f"Review the attached PDF for detailed timestamps and evidence.\n"
            f"Exam date: {exam_start_date},\n\n"
            f"Regards,\nSmart Detection System"
        )

        return self._send_with_attachment(subject, body, report_path)

    def _send_with_attachment(self, subject, body, attachment_path):
        try:
            msg = MIMEMultipart()
            msg["From"] = self.sender_email
            msg["To"] = self.receiver_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))

            with open(attachment_path, "rb") as file:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(file.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(attachment_path)}")
                msg.attach(part)

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.password)
                server.sendmail(self.sender_email, self.receiver_email, msg.as_string())

            print(f"✅ Email sent successfully to {self.receiver_email}: {os.path.basename(attachment_path)}")
            return True

        except Exception as e:
            print(f"❌ Email sending failed: {e}")
            return False

    def generate_exam_report(self, folder_path, detection_count, exam_duration, exam_start_date, exam_end_date):
        try:
            if not os.path.exists(folder_path):
                raise FileNotFoundError(f"Folder not found: {folder_path}")

            exam_name = os.path.basename(folder_path)
            report_path = os.path.join(folder_path, f"{exam_name}_report.pdf")

            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)
            pdf.cell(200, 10, txt="EXAM MONITORING REPORT", ln=True, align="C")
            pdf.ln(10)

            pdf.cell(200, 10, txt=f"Exam Name: {exam_name}", ln=True)
            pdf.cell(200, 10, txt=f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)

            if exam_start_date and exam_duration:
                pdf.cell(200, 10, txt=f"Period: {exam_start_date.strftime('%Y-%m-%d %H:%M')} - {exam_end_date.strftime('%H:%M')}", ln=True)
                pdf.cell(200, 10, txt=f"Duration: {exam_duration} minutes", ln=True)

            pdf.cell(200, 10, txt="--- DETECTED DEVICES ---", ln=True)
            pdf.cell(200, 10, txt=f"Total Detections: {detection_count}", ln=True)

            image_files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            pdf.cell(200, 10, txt=f"Saved Evidence Images: {len(image_files)}", ln=True)

            pdf.output(report_path)
            print(f"✅ Report generated at: {report_path}")
            return report_path

        except Exception as e:
            print(f"❌ Report generation error: {e}")
            return None
