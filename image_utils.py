import cv2
from datetime import datetime
from PIL import Image, ImageTk
from config import get_folder_path

def save_detected_image(frame, label, confidence):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_path = f"{get_folder_path()}/{label}_{confidence:.2f}_{timestamp}.jpg"
    cv2.imwrite(image_path, frame)
    return image_path

def get_tk_image(img_path, size=(200, 150)):
    img = Image.open(img_path).resize(size)
    return ImageTk.PhotoImage(img)
