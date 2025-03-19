import cv2 as cv
import numpy as np

cap = cv.VideoCapture(0)

if not cap.isOpened():
    print("Camera cannot opened!")
    exit()


while True:
    ret, frame = cap.read()  
    if not ret:
        print("image cannot be taken")
        break
    cv.imshow("Camera stream", frame)
    if cv.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv.destroyAllWindows()