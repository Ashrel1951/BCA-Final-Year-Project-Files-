from sklearn.neighbors import KNeighborsClassifier
import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Try to import speech module for Windows
try:
    from win32com.client import Dispatch
    
    def speak(text):
        try:
            speaker = Dispatch("SAPI.SpVoice")
            speaker.Speak(text)
        except:
            print(f"Speech: {text}")
except ImportError:
    def speak(text):
        print(f"Speech: {text}")

# Create necessary directories
os.makedirs("Attendance", exist_ok=True)
os.makedirs("data", exist_ok=True)

# Initialize video capture
video = cv2.VideoCapture(0)
if not video.isOpened():
    print("Error: Could not open camera")
    exit()

# Load face detector
cascade_path = 'data/haarcascade_frontalface_default.xml'
if not os.path.exists(cascade_path):
    print(f"Error: {cascade_path} not found")
    print("Please download the file and place it in the data folder")
    exit()

facedetect = cv2.CascadeClassifier(cascade_path)

# Check if training data exists
if not os.path.exists('data/names.pkl') or not os.path.exists('data/faces_data.pkl'):
    print("Error: Training data not found!")
    print("Please run training script first to collect face data")
    exit()

# Load training data
try:
    with open('data/names.pkl', 'rb') as w:
        LABELS = pickle.load(w)
    with open('data/faces_data.pkl', 'rb') as f:
        FACES = pickle.load(f)
except Exception as e:
    print(f"Error loading training data: {e}")
    exit()

print(f'Shape of Faces matrix: {FACES.shape}')
print(f'Number of training samples: {len(LABELS)}')

# Train KNN classifier
if len(FACES) == 0 or len(LABELS) == 0:
    print("Error: No training data available")
    exit()

knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(FACES, LABELS)

# Try to load background image (optional)
try:
    imgBackground = cv2.imread("background.png")
    if imgBackground is None:
        print("Warning: background.png not found or cannot be read")
        use_background = False
    else:
        use_background = True
        print("Background image loaded successfully")
except:
    print("Note: background.png not found, using plain display")
    use_background = False

COL_NAMES = ['NAME', 'TIME', 'DATE']
attendance_list = []

print("\n" + "="*50)
print("FACE RECOGNITION ATTENDANCE SYSTEM")
print("="*50)
print("\nControls:")
print("• Press 'o' to mark attendance")
print("• Press 's' to speak recognized name")
print("• Press 'q' to quit")
print("\nSystem is running...")

while True:
    ret, frame = video.read()
    if not ret:
        print("Error: Failed to capture frame")
        break
    
    # Create display frame
    if use_background:
        display_frame = imgBackground.copy()
    else:
        display_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        display_frame[:] = (40, 40, 40)  # Dark gray background
    
    # Flip frame horizontally for mirror effect
    frame = cv2.flip(frame, 1)
    
    # Convert to grayscale for face detection
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Detect faces
    faces = facedetect.detectMultiScale(gray, 1.3, 5, minSize=(100, 100))
    
    current_person = None
    
    for (x, y, w, h) in faces:
        # Extract and process face
        crop_img = frame[y:y+h, x:x+w]
        
        try:
            # Resize face to 50x50 and flatten
            resized_img = cv2.resize(crop_img, (50, 50))
            flattened_img = resized_img.flatten().reshape(1, -1)
            
            # Predict
            output = knn.predict(flattened_img)
            confidence = knn.predict_proba(flattened_img)
            max_confidence = np.max(confidence[0])
            
            # Only accept if confidence > 50%
            if max_confidence > 0.5:
                current_person = output[0]
                
                # Draw face rectangle
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Draw name background
                cv2.rectangle(frame, (x, y-40), (x+w, y), (0, 200, 0), -1)
                
                # Display name and confidence
                display_text = f"{current_person} ({max_confidence*100:.1f}%)"
                cv2.putText(frame, display_text, (x+5, y-10), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Draw face landmarks
                face_center = (x + w//2, y + h//2)
                cv2.circle(frame, face_center, 5, (255, 0, 0), -1)
                cv2.line(frame, (x, y+h//2), (x+w, y+h//2), (0, 255, 255), 1)
                cv2.line(frame, (x+w//2, y), (x+w//2, y+h), (0, 255, 255), 1)
                
        except Exception as e:
            print(f"Face processing error: {e}")
    
    # Resize frame to fit display
    frame_resized = cv2.resize(frame, (640, 480))
    
    # Add frame to display
    if use_background:
        display_frame[120:600, 320:960] = frame_resized
    else:
        display_frame[120:600, 320:960] = frame_resized
    
    # Add header text
    cv2.putText(display_frame, "Face Recognition Attendance System", 
                (320, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
    
    # Add status information
    status_text = f"Faces Detected: {len(faces)}"
    cv2.putText(display_frame, status_text, 
                (320, 620), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Add control instructions
    controls = "Press 'o': Mark Attendance | 's': Speak Name | 'q': Quit"
    cv2.putText(display_frame, controls, 
                (100, 680), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 255), 1)
    
    # Show display frame
    cv2.imshow("Attendance System", display_frame)
    
    key = cv2.waitKey(1) & 0xFF
    
    if key == ord('o'):  # Mark attendance
        if current_person:
            speak(f"Attendance marked for {current_person}")
            
            # Get current time
            ts = time.time()
            date_str = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
            time_str = datetime.fromtimestamp(ts).strftime("%H:%M:%S")
            
            # Prepare attendance data
            attendance = [current_person, time_str, date_str]
            
            # Save to CSV
            filename = f"Attendance/Attendance_{date_str}.csv"
            file_exists = os.path.exists(filename)
            
            try:
                with open(filename, "a", newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    if not file_exists:
                        writer.writerow(COL_NAMES)
                    writer.writerow(attendance)
                
                print(f"\n✓ Attendance marked for: {current_person}")
                print(f"  Time: {time_str}")
                print(f"  Date: {date_str}")
                print(f"  Saved to: {filename}")
                
                # Visual feedback
                cv2.putText(display_frame, f"ATTENDANCE MARKED: {current_person}", 
                          (320, 650), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.imshow("Attendance System", display_frame)
                cv2.waitKey(2000)  # Show feedback for 2 seconds
                
            except Exception as e:
                print(f"Error saving attendance: {e}")
        else:
            speak("No face detected")
            print("No face detected to mark attendance")
    
    elif key == ord('s'):  # Speak current person
        if current_person:
            speak(f"Hello {current_person}")
        else:
            speak("No one recognized")
    
    elif key == ord('q'):  # Quit
        speak("System shutting down")
        print("\nShutting down...")
        break

# Cleanup
video.release()
cv2.destroyAllWindows()