import tkinter as tk
import subprocess
import os
from tkinter import messagebox, ttk
from tkcalendar import DateEntry
from PIL import ImageTk 
from datetime import datetime
from PIL import Image

from .config import Config
from .app_state import AppState
from .alert_window import show_alert_window


class AppGUI:
    def __init__(self, root, camera, state, on_start_exam=None):
        self._init_root(root)
        self._init_camera(camera)
        self._init_state(state)
        self._build_ui()
        self._initialize_state()
        self.fullscreen = True
        self.start_time = None

        # Callbacks
        self.state.last_image_callback = self.update_last_image
        self.state.detection_count_callback = self.update_detection_count
        self.state.log_callback = self.log
        self.state.on_exam_started_callback = self.on_exam_started
        self.state.on_exam_finished_callback = self.on_exam_finished
        self.state.on_new_capture_callback = self.on_new_capture

        # initiate functions
        self.state.log("GUI interface has been started.")
        self.state.set_placeholder_image()

    def _init_root(self, root):
        self.root = root
        self.root.title("Smart Exam Detection System")
        self.root.state("zoomed")
        self.root.minsize(800, 600)
        self.root.configure(bg="#222222")

    def _init_camera(self, camera):
        self.camera = camera

    def _init_state(self, state):
        self.state: AppState = state

    def minimize_window(self):
        self.root.iconify()

    def _build_ui(self):
        self._build_main_frame()
        self._build_right_panel_widgets()

    def _initialize_state(self):
        self.refresh_folder_list()


    def _build_main_frame(self):
        main_frame = tk.Frame(self.root, bg="#222222")
        main_frame.pack(fill=tk.BOTH, expand=True)
        self.video_panel = tk.Label(main_frame, bg="black")
        self.video_panel.place(relx=0, rely=0, relwidth=0.75, relheight=1)
        self.right_panel = tk.Frame(main_frame, bg="#333333")
        self.right_panel.place(relx=0.75, rely=0, relwidth=0.25, relheight=1)
        self.right_panel.pack_propagate(False)

    def _build_right_panel_widgets(self):
        self._build_last_image_section()
        self._build_exam_info_section()
        self._build_folder_list()
        self._build_log_section()

    def _build_last_image_section(self):
        tk.Label(self.right_panel, text="Last Captured Image", bg="#333333", fg="white", font=("Arial", 12)).pack(pady=(10, 5))
        self.last_image_canvas = tk.Label(self.right_panel, bg="gray", width=320, height=180)
        self.last_image_canvas.pack(pady=5)


    def update_last_image(self, pil_image):
        photo = ImageTk.PhotoImage(pil_image)
        self.last_image_canvas.config(image=photo)
        self.last_image_canvas.image = photo  # referansı tutmak şart


    def _build_exam_info_section(self):
        bottom_panel = tk.Frame(self.right_panel, bg="#444444")
        bottom_panel.pack(fill=tk.BOTH, expand=True, pady=10)

        exam_info_frame = tk.Frame(bottom_panel, bg="#555555")
        exam_info_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Sol panel: sınav bilgileri
        left_info = tk.Frame(exam_info_frame, bg="#555555")
        left_info.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.add_label_entry(left_info, "Exam Name", "exam_name")
        #self.add_label_entry(left_info, "Süre (dakika)", "exam_duration")
        options = [1] + [i for i in range(15, 181, 15)]
        self.add_label_combobox(left_info, "Duration (minute)", "exam_duration", options)

        date_label = tk.Label(left_info, text="Exam Date", bg="#555555", fg="white")
        date_label.pack(pady=(10, 0))
        self.exam_date = DateEntry(left_info, width=18)
        self.exam_date.pack(pady=(0, 10))

        button_frame = tk.Frame(left_info, bg="#555555")
        button_frame.pack(pady=5)

        self.start_button = tk.Button(button_frame, text="Start Exam", command=self.start_exam)
        self.start_button.pack(side=tk.LEFT, padx=5)

        self.finish_button = tk.Button(button_frame, text="Finish Now", command=self.confirm_finish_exam, state="disabled")
        self.finish_button.pack(side=tk.LEFT, padx=5)

        # ✅ Orta siyah çizgi (dikey kolon gibi)
        divider = tk.Frame(exam_info_frame, bg="black", width=5)
        divider.pack(side=tk.LEFT, fill=tk.Y, padx=10)

        # Sağ panel: sayaç ve tespit sayısı
        right_info = tk.Frame(exam_info_frame, bg="#555555")
        right_info.pack(side=tk.RIGHT, fill=tk.Y, expand=True, padx=5)

        self.timer_label = tk.Label(right_info, text="Countdown: 00:00", bg="#555555", fg="white", font=("Arial", 14))
        self.timer_label.pack(pady=(10, 5))

        self.detection_count = tk.Label(right_info, text="Number of Detections: 0", bg="#555555", fg="white", font=("Arial", 14))
        self.detection_count.pack(pady=(5, 10))

    def _build_folder_list(self):
        tk.Label(self.right_panel, text="Folders", bg="#333333", fg="white").pack(pady=(5, 0))

        listbox_frame = tk.Frame(self.right_panel, bg="#333333")
        listbox_frame.pack(fill=tk.BOTH, expand=True)

        self.folder_tree = ttk.Treeview(listbox_frame, columns=("folder",), show="headings")
        self.folder_tree.heading("folder", text="Folder Name")
        self.folder_tree.column("folder", anchor="w")
        self.folder_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=self.folder_tree.yview)
        self.folder_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        open_exams_button = tk.Button(self.right_panel, text="Open Main folder", command=self.state.open_exams_folder, bg="#444444", fg="white")
        open_exams_button.pack(pady=(5, 0))

        self.folder_tree.bind("<<TreeviewSelect>>", self.on_folder_tree_select)
        self.folder_tree.bind("<Double-1>", self.on_folder_double_click)

    def _build_log_section(self):
        tk.Label(self.right_panel, text="Logs", bg="#333333", fg="white").pack(pady=(10, 0))
        text_frame = tk.Frame(self.right_panel, bg="#333333")
        text_frame.pack(fill=tk.BOTH, expand=True)
        scrollbar_text = tk.Scrollbar(text_frame)
        scrollbar_text.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text = tk.Text(text_frame, height=5, bg="#1e1e1e", fg="white", yscrollcommand=scrollbar_text.set)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_text.config(command=self.log_text.yview)
    
        
    # Yerleşim için yardımcı fonksiyon
    def add_label_entry(self, parent, label, attr_name):
        frame = tk.Frame(parent, bg="#555555")
        frame.pack(pady=(5, 5))
        label_widget = tk.Label(frame, text=label, bg="#555555", fg="white")
        label_widget.pack()
        entry = tk.Entry(frame, width=20)
        entry.pack()
        setattr(self, attr_name, entry)

    def add_label_combobox(self, parent, label, attr_name, options):
        frame = tk.Frame(parent, bg="#555555")
        frame.pack(pady=(5, 5))
        label_widget = tk.Label(frame, text=label, bg="#555555", fg="white")
        label_widget.pack()
        
        combobox = ttk.Combobox(frame, values=options, state="readonly", width=18)
        combobox.pack()
        combobox.current(0)  # İlk öğe seçili gelsin
        setattr(self, attr_name, combobox)

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)

    def on_folder_double_click(self, event):
        selected = self.folder_tree.selection()
        if selected:
            folder_name = self.folder_tree.item(selected[0])["values"][0]
            full_path = os.path.join(Config.ROOT_FOLDER_PATH, folder_name)
            if os.path.exists(full_path):
                subprocess.Popen(f'explorer "{full_path}"')

    def on_folder_tree_select(self, event):
        selected = self.folder_tree.selection()
        if not selected:
            return

        item_id = selected[0]
        folder_name = self.folder_tree.item(item_id)["text"]

        # Eğer Exams düğümüne tıklanırsa işlem yapma
        if folder_name == Config.ROOT_FOLDER_PATH:
            return

        folder_path = os.path.join(Config.ROOT_FOLDER_PATH, folder_name)
        
        Config.set_folder_name(folder_name)
        Config.set_folder_path(folder_path)

        last_image_path = self.state.find_last_image_in_folder(folder_path)
        if last_image_path:
            try:
                self.state.set_placeholder_image(last_image_path)
            except Exception as e:
                self.state.log(f"Error opening image: {e}")
                self.state.set_placeholder_image()
        else:
            self.state.set_placeholder_image()

    def refresh_folder_list(self):
        # Mevcut tüm itemları temizle
        for item in self.folder_tree.get_children():
            self.folder_tree.delete(item)

        # Exams altındaki klasörleri ekle
        root_paths = Config.get_root_folders()
        if not root_paths:
            self.state.log("The folder was not found or the 'Exams' folder is empty.")
            return

        for folder_path in root_paths:
            folder_name = os.path.basename(folder_path)
            self.folder_tree.insert('', 'end', text=folder_name, values=(folder_name,))


    def on_folder_selected(self, event):
        selected = self.folder_tree.selection()
        if selected:
            folder_name = self.folder_tree.item(selected[0], 'text')
            folder_path = os.path.join(self.state.root_folder_path, folder_name)
            
            Config.set_folder_name(folder_name)
            Config.set_folder_path(folder_path)
            
            last_image = self.state.find_last_image_in_folder(folder_path)
            if last_image:
                img = Image.open(last_image)
                self.update_last_image(img)
                self.state.log(f"The last image in the selected folder is shown: {last_image}")
            else:
                self.state.set_placeholder_image()
                self.state.log(f"There are no images in the selected folder: {folder_name}")

    def start_exam(self):
        exam_name = self.exam_name.get().strip()
        if not exam_name:
            self.state.log("Please enter a valid exam name!")
            return False
        try:
            exam_duration = int(self.exam_duration.get())
        except ValueError:
            self.state.log("Please enter a valid time !")
            return
        
        exam_date = self.exam_date.get_date()
        
        if self.state.start_exam(exam_name, exam_duration, exam_date):
            self.update_detection_count()
            self.update_countdown_timer()
            self.update_start_finish_button_states()

    def on_exam_started(self, folder_name):
        self.refresh_folder_list()
        # Treeview’de klasörü seç
        for item in self.folder_tree.get_children():
            if self.folder_tree.item(item, "text") == folder_name:
                self.folder_tree.selection_set(item)
                self.folder_tree.focus(item)
                self.folder_tree.event_generate("<<TreeviewSelect>>")
                break
        else:
            self.state.set_placeholder_image()

    def on_exam_finished(self):
        self.state.countdown_active = False
        self.timer_label.config(text="Countdown: --:--")
        self.update_start_finish_button_states()
        self.state.countdown_seconds = 0
        # Ekstra temizlik gerekiyorsa burada yapılabilir.

    def update_countdown_timer(self):
        still_active, remaining = self.state.tick_timer()

        if still_active:
            mins, secs = divmod(remaining, 60)
            self.timer_label.config(text=f"Countdown: {mins:02}:{secs:02}")
            self.root.after(1000, self.update_countdown_timer)
        else:
            self.state.finish_exam(reason="Time is up")
            self.update_start_finish_button_states()
            self.state.send_exam_report()

    
    def finish_exam_due_to_timeout(self):
        self.timer_label.config(text="Time is up!")
        self.state.log("The exam period is over, the detection count is reset.")

        self.state.reset_states()
        self.update_detection_count()
        self.update_start_finish_button_states()
        self.state.send_exam_report()

    def confirm_finish_exam(self):
        confirm = messagebox.askyesno("Finish Exam", "Are you sure you want to finish the exam?")
        if confirm:
            self.state.finish_exam(reason="Finished manually by user")

    def cancel_exam(self):
        confirm = messagebox.askyesno("Cancel Exam", "Are you sure you want to cancel the exam?")
        if confirm:
            self.state.cancel_exam()
            self.state.send_exam_report()

    def update_detection_count(self):
        counter = self.state.detection_counter
        self.detection_count.config(text=f"Number of Detections: {counter}")

    def confirm_end_exam(self):
        result = messagebox.askyesno("Approval", "Are you sure you want to finish the exam?")
        if result:
            self.timer_label.config(text="The exam has been stopped.")
            self.state.log("The exam has ended.")
            self.update_detection_count()
            self.update_start_finish_button_states()
            self.state.send_exam_report()
            self.state.reset_states()
        else:
            self.state.log("The exam continues.")

    def update_timer_label(self):
        if not self.state.exam_active:
            self.timer_label.config(text="The exam has been stopped.")

    def update_start_finish_button_states(self):    
        if self.state.exam_active:
            self.start_button.config(state="disabled")
            self.finish_button.config(state="normal")
        else:
            self.start_button.config(state="normal")
            self.finish_button.config(state="disabled")

    # Yeni tespit yapıldığında çağrılabilir (örneğin kameradan resim kaydedilince)

    def on_new_capture(self, image_path, label, confidence, email_success):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_text = f"[{timestamp}] Detected: {label} ({confidence:.2f}) - "
        log_text += "📧 Email Sent ✅" if email_success else "❌ Email Failed!"
        show_alert_window(label, confidence, image_path)
        self.state.log(log_text)
        self.state.set_placeholder_image(image_path)
        self.state.increment_detection()
