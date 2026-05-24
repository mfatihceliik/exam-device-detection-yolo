import os

class Config:
    PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "best_model7.pt")
    CONFIDENCE_THRESHOLD = 0.85
    TARGET_CLASSES = [0, 1, 2]
    CURRENT_EXAM_PATH = None
    FOLDER_NAME = None
    FOLDER_PATH = None
    EXAM_NAME = None
    ROOT_FOLDER_PATH = os.path.join(PROJECT_ROOT, "exams")
    NO_IMAGE_PATH = os.path.join(PROJECT_ROOT, "assets", "no_image.jpeg")

    @classmethod
    def set_exam_name(cls, name):
        cls.EXAM_NAME = name

    @classmethod
    def set_folder_name(cls, name):
        cls.FOLDER_NAME = name

    @classmethod
    def set_folder_path(cls, path):
        cls.FOLDER_PATH = path

    @classmethod
    def set_current_exam_path(cls, path):
        cls.CURRENT_EXAM_PATH = path

    @classmethod
    def get_root_folders(cls):
        base_path = cls.ROOT_FOLDER_PATH
        return [d for d in os.listdir(base_path) if os.path.isdir(os.path.join(base_path, d))] if os.path.exists(base_path) else []

    @classmethod
    def find_no_image_path(cls):
        return cls.NO_IMAGE_PATH

    @classmethod
    def get_folder_root_path(cls):
        return cls.get_root_folders()
