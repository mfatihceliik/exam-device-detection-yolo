import tkinter as tk
from tkinter import ttk
import threading
import time
from PIL import Image, ImageTk
import platform
import os

last_alert_time = 0
alert_lock = threading.Lock()

def play_sound():
    try:
        if platform.system() == "Windows":
            import winsound
            winsound.Beep(1000, 300)  # frekans, ms
        else:
            # MacOS/Linux
            os.system('play -nq -t alsa synth 0.3 sine 1000')  # Play tone (Linux)
    except:
        print("Sound failed")

def show_alert_window(label, confidence, image_path):
    global last_alert_time

    with alert_lock:
        now = time.time()
        if now - last_alert_time < 10:
            return  # 10 saniye içinde başka pencere açma
        last_alert_time = now

    def close_window(window):
        window.destroy()

    def create_window():
        window = tk.Tk()
        window.title("Object Detected")
        window.attributes("-topmost", True)

        # Uyarı sesi çal
        threading.Thread(target=play_sound).start()

        # Mesaj
        msg = f"Detected: {label}\nConfidence: {confidence:.2f}"
        tk.Label(window, text=msg, font=("Arial", 14), pady=10).pack()

        # Görsel göster
        img = Image.open(image_path)
        tk_img = ImageTk.PhotoImage(img)
        img_label = tk.Label(window, image=tk_img)
        img_label.image = tk_img
        img_label.pack()

        # Progress Bar
        progress = ttk.Progressbar(window, length=300, mode='determinate', maximum=10)
        progress.pack(pady=10)

        def update_progress(i=0):
            if i >= 10:
                close_window(window)
                return
            progress['value'] = i + 1
            window.after(1000, update_progress, i + 1)

        update_progress()

        # Kapat butonu
        btn = tk.Button(window, text="Kapat", command=lambda: close_window(window))
        btn.pack(pady=5)

        window.mainloop()

    threading.Thread(target=create_window).start()
