import cv2
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageTk


def save_detected_image(frame, label, confidence, folder_path):
    output_dir = Path(folder_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_path = output_dir / f"{label}_{confidence:.2f}_{timestamp}.jpg"
    cv2.imwrite(str(image_path), frame)
    return str(image_path)

def get_tk_image(img_path, size=(200, 150)):
    img = Image.open(img_path).resize(size)
    return ImageTk.PhotoImage(img)
