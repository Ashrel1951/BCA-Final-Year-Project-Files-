import cv2
import pickle
import numpy as np
import os

# Load face detector
face_cascade = cv2.CascadeClassifier('data/haarcascade_frontalface_default.xml')

# Create directories if they don't exist
os.makedirs('data', exist_ok=True)

# Initialize lists to store face data and labels
faces_data = []
labels = []

# Start capturing video
video = cv2.VideoCapture(0)

# Ask for the person's name
name = input("Enter the person's name: ")

# Collect 100 face samples
count = 0
while count < 100:
    ret, frame = video.read()
    if not ret:
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    for (x, y, w, h) in faces:
        # Crop the face region
        face = frame[y:y+h, x:x+w]
        # Resize the face to 50x50
        face_resized = cv2.resize(face, (50, 50))
        # Convert to 1D array and append to faces_data
        faces_data.append(face_resized.flatten())
        labels.append(name)
        count += 1
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(frame, f"Sample: {count}/100", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.imshow("Collecting Faces", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

video.release()
cv2.destroyAllWindows()

# Convert lists to numpy arrays
faces_data = np.array(faces_data)
labels = np.array(labels)

# Save the data
with open('data/faces_data.pkl', 'wb') as f:
    pickle.dump(faces_data, f)
with open('data/names.pkl', 'wb') as f:
    pickle.dump(labels, f)

print(f"Collected {count} samples for {name}.")