from sklearn.neighbors import KNeighborsClassifier
import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime


from win32com.client import Dispatch

def speak(str1):
    speak=Dispatch(("SAPI.SpVoice"))
    speak.Speak(str1)

video=cv2.VideoCapture(0)
facedetect=cv2.CascadeClassifier('data/haarcascade_frontalface_default.xml')

# Check if required files exist
if not os.path.exists('data/names.pkl'):
    print("ERROR: 'data/names.pkl' not found!")
    print("Please run 'add_faces.py' first to add faces to the database.")
    exit(1)

# Check for faces_data.pkl first, then faces.pkl as fallback
faces_file = None
if os.path.exists('data/faces_data.pkl'):
    faces_file = 'data/faces_data.pkl'
elif os.path.exists('data/faces.pkl'):
    faces_file = 'data/faces.pkl'
    print("Note: Using 'faces.pkl' instead of 'faces_data.pkl'")
else:
    print("ERROR: Neither 'data/faces_data.pkl' nor 'data/faces.pkl' found!")
    print("Please run 'add_faces.py' first to add faces to the database.")
    exit(1)

with open('data/names.pkl', 'rb') as w:
    LABELS=pickle.load(w)
with open(faces_file, 'rb') as f:
    FACES=pickle.load(f)

print('Shape of Faces matrix --> ', FACES.shape)
print(f'Number of face samples: {len(FACES)}')
print(f'Number of name labels: {len(LABELS)}')

# Show what names are in the database
unique_names = list(set(LABELS))
print(f'\nNames in database: {unique_names}')

# Check if FACES and LABELS have matching lengths
if len(FACES) != len(LABELS):
    print(f"\n⚠ WARNING: Mismatch detected!")
    print(f"   Face samples: {len(FACES)}")
    print(f"   Name labels: {len(LABELS)}")
    
    # Trim to the minimum length to fix the mismatch
    min_length = min(len(FACES), len(LABELS))
    print(f"\n   Fixing by using first {min_length} samples from both...")
    FACES = FACES[:min_length]
    LABELS = LABELS[:min_length]
    print(f"   ✓ Fixed: Now using {len(FACES)} matching samples\n")

# Normalize face data for better recognition
print("Normalizing face data...")
FACES = FACES.astype(np.float32)
# Normalize to 0-1 range
FACES = (FACES - FACES.min()) / (FACES.max() - FACES.min() + 1e-8)

# Ensure LABELS is a list
if isinstance(LABELS, np.ndarray):
    LABELS = LABELS.tolist()

# Use more neighbors for better accuracy
num_neighbors = min(5, len(FACES))
knn=KNeighborsClassifier(n_neighbors=num_neighbors, weights='distance')
knn.fit(FACES, LABELS)
print(f"✓ Model trained successfully with {len(FACES)} samples")
print(f"  Using {num_neighbors} neighbors for matching")

COL_NAMES = ['NAME', 'TIME']

# Track marked attendance to avoid duplicates
marked_attendance = {}  # {name: last_marked_time}
cooldown_seconds = 30  # Prevent marking same person within 30 seconds

# Confidence threshold - adjust based on your data
# Higher values = more lenient (recognizes more faces, but might have false matches)
# Lower values = more strict (fewer false matches, but might miss some faces)
confidence_threshold = 5000  # Increased threshold to be more lenient

print(f"\nStarting face recognition...")
print(f"Confidence threshold: {confidence_threshold}")
print("Press 'q' to quit\n")

while True:
    ret,frame=video.read()
    gray=cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces=facedetect.detectMultiScale(gray, 1.3 ,5)
    
    ts=time.time()
    date=datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
    timestamp=datetime.fromtimestamp(ts).strftime("%H:%M-%S")
    exist=os.path.isfile("Attendance/Attendance_" + date + ".csv")
    
    for (x,y,w,h) in faces:
        crop_img=frame[y:y+h, x:x+w, :]
        resized_img=cv2.resize(crop_img, (50,50))
        
        # Normalize the input image the same way as training data
        resized_img_flat = resized_img.flatten().astype(np.float32)
        # Normalize to 0-1 range (same as training data)
        resized_img_normalized = (resized_img_flat - resized_img_flat.min()) / (resized_img_flat.max() - resized_img_flat.min() + 1e-8)
        resized_img_normalized = resized_img_normalized.reshape(1, -1)
        
        # Get prediction and distance to check confidence
        num_neighbors = min(5, len(FACES))
        distances, indices = knn.kneighbors(resized_img_normalized, n_neighbors=num_neighbors)
        min_distance = np.min(distances)  # Use minimum distance (best match)
        avg_distance = np.mean(distances)
        
        # Get predicted name
        output = knn.predict(resized_img_normalized)
        person_name = str(output[0])
        
        # Get probabilities for all classes
        try:
            probabilities = knn.predict_proba(resized_img_normalized)[0]
            classes = knn.classes_
            max_prob_idx = np.argmax(probabilities)
            confidence_score = probabilities[max_prob_idx] * 100
        except:
            confidence_score = 0
        
        # Check if match is confident enough
        # Lower distance = better match, but also check probability
        is_known_face = min_distance < confidence_threshold and confidence_score > 30
        
        # Debug info (will show on screen)
        debug_text = f"Dist: {min_distance:.1f} | Conf: {confidence_score:.0f}%"
        
        if not is_known_face:
            person_name = "Unknown"
            # Draw rectangle in red for unknown faces
            cv2.rectangle(frame, (x,y), (x+w, y+h), (0,0,255), 2)
            cv2.rectangle(frame, (x,y-40), (x+w,y), (0,0,255), -1)
            cv2.putText(frame, "Unknown", (x,y-15), cv2.FONT_HERSHEY_COMPLEX, 0.7, (255,255,255), 2)
            cv2.putText(frame, debug_text, (x, y+h+20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,255), 1)
            cv2.putText(frame, "Add face: python add_faces.py", (x, y+h+45), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0,0,255), 1)
            # Print debug info to console
            print(f"Unknown face detected - Distance: {min_distance:.1f} (threshold: {confidence_threshold})")
        else:
            # Check if this person should be marked (cooldown check)
            should_mark = True
            if person_name in marked_attendance:
                time_since_last = ts - marked_attendance[person_name]
                if time_since_last < cooldown_seconds:
                    should_mark = False
            
            # Automatically mark attendance if face is recognized and cooldown passed
            if should_mark:
                attendance=[person_name, str(timestamp)]
                marked_attendance[person_name] = ts
                
                if exist:
                    with open("Attendance/Attendance_" + date + ".csv", "a") as csvfile:
                        writer=csv.writer(csvfile)
                        writer.writerow(attendance)
                    csvfile.close()
                else:
                    with open("Attendance/Attendance_" + date + ".csv", "a") as csvfile:
                        writer=csv.writer(csvfile)
                        writer.writerow(COL_NAMES)
                        writer.writerow(attendance)
                    csvfile.close()
                
                speak(f"Attendance Taken for {person_name}")
                print(f"Attendance marked: {person_name} at {timestamp}")
            
            # Draw rectangle and name on frame (green for known faces)
            cv2.rectangle(frame, (x,y), (x+w, y+h), (0,255,0), 2)
            cv2.rectangle(frame, (x,y-40), (x+w,y), (0,255,0), -1)
            cv2.putText(frame, person_name, (x,y-15), cv2.FONT_HERSHEY_COMPLEX, 1, (255,255,255), 2)
            
            # Show distance info
            cv2.putText(frame, debug_text, (x, y+h+20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 1)
            
            # Show status
            if not should_mark:
                cv2.putText(frame, "Already Marked", (x, y+h+45), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)
            else:
                cv2.putText(frame, "Attendance Marked!", (x, y+h+45), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)
    
    # Display the frame directly without background
    # Show current threshold on screen
    cv2.putText(frame, f"Threshold: {confidence_threshold} (Press +/- to adjust)", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
    
    cv2.imshow("Face Recognition Attendance System - Press 'q' to quit, +/- to adjust threshold", frame)
    k=cv2.waitKey(1)
    
    # Adjust threshold with +/- keys
    if k==ord('+') or k==ord('='):
        confidence_threshold += 500
        print(f"Threshold increased to: {confidence_threshold}")
    elif k==ord('-') or k==ord('_'):
        confidence_threshold = max(500, confidence_threshold - 500)
        print(f"Threshold decreased to: {confidence_threshold}")
    
    if k==ord('q'):
        break
video.release()
cv2.destroyAllWindows()

