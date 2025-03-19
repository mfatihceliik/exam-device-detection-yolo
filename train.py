from ultralytics import YOLO
import os


def main():
    base_path = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(base_path, 'dataset')
    data_yaml_path = os.path.join(dataset_path, 'data.yaml')


    model = YOLO("yolo11m.pt")  

    model.train(
        data=data_yaml_path, 
        epochs=20, 
        batch=16, 
        imgsz=640,
        workers=0,
        device=0
    )  

if __name__ == '__main__':
    main()

# python train.py
