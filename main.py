import tkinter as tk
from app_gui import AppGUI
import cv2
from PIL import Image, ImageTk
from camera_handler import CameraHandler
from app_state import AppState
from email_service import EmailService

def main():
    root = tk.Tk()
    
    emailService = EmailService()
    appState = AppState(emailService)
    camera = CameraHandler(appState, emailService)
    app = AppGUI(root, camera, appState)
    
    # CameraHandler'i, yeni resim yakalandığında GUI'yi bilgilendirmek için callback ile başlat
    #camera = CameraHandler(on_new_capture_callback=app.on_new_capture)

    def update_frame():
        frame, detections = camera.get_frame_with_detections()
        if frame is not None:
            # OpenCV'den Tkinter formatına çevirip video panelde göster
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(frame_rgb)
            img_pil = img_pil.resize((int(root.winfo_width()*0.75), root.winfo_height()))
            img_tk = ImageTk.PhotoImage(img_pil)

            app.video_panel.config(image=img_tk)
            app.video_panel.image = img_tk
        
        root.after(30, update_frame)

    # Başlangıçta placeholder resmi göster
    #app.state.set_placeholder_image()
    
    update_frame()
    root.mainloop()
    camera.release()

if __name__ == "__main__":
    main()

# python main.py