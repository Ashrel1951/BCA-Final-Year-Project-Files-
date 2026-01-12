import cv2
import os

cam = cv2.VideoCapture(0)
detector = cv2.CascadeClassifier(r'D:\BCA Final Year Project Files\data\haarcascade_frontalface_default.xml')
face_id = input('Enter numeric user ID: ')
name = input('Enter name: ')

os.makedirs('dataset', exist_ok=True)
count = 0

while True:
    ret, img = cam.read()
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = detector.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        count += 1
        cv2.imwrite(f"dataset/User.{face_id}.{count}.jpg", gray[y:y+h, x:x+w])
        cv2.rectangle(img, (x, y), (x+w, y+h), (255, 0, 0), 2)

    cv2.imshow('Capturing Faces', img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    elif count >= 30:
        break

cam.release()
cv2.destroyAllWindows()
