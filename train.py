from ultralytics import YOLO
import os

def main():
    base_path = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(base_path, 'dataset')
    data_yaml_path = os.path.join(dataset_path, 'data.yaml')

    model = YOLO("yolo11s.pt")  
    model.train(
    data=data_yaml_path,  
    imgsz=512,              
    batch=64,               
    device=0,               
    workers=16,              

    optimizer='AdamW',
    lr0=0.002,

    mosaic=True,            
    mixup=False,
    hsv_h=0.015,            
    hsv_s=0.5,
    hsv_v=0.3,
    degrees=10,
    translate=0.05,
    scale=0.3,
    shear=0.2,
    flipud=0.2,
    fliplr=0.5,
)

if __name__ == '__main__':
    main()

# python train.py
