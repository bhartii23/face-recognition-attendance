import cv2
import pickle
import numpy as np
import os

print("=" * 50)
print("FACE REGISTRATION SYSTEM")
print("=" * 50)
print("\nInstructions:")
print("1. Position your face in front of the camera")
print("2. Make sure your face is clearly visible")
print("3. Keep still and wait for 100 images to be captured")
print("4. Press 'q' to quit early (minimum 10 images recommended)")
print("=" * 50)

video=cv2.VideoCapture(0)
facedetect=cv2.CascadeClassifier('data/haarcascade_frontalface_default.xml')

faces_data=[]

i=0

name=input("\nEnter Your Name: ").strip()
if not name:
    print("Error: Name cannot be empty!")
    exit(1)

print(f"\nStarting face capture for: {name}")
print("Look at the camera and keep still...\n")

while True:
    ret,frame=video.read()
    if not ret:
        print("Error: Could not read from camera!")
        break
    
    gray=cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces=facedetect.detectMultiScale(gray, 1.3, 5)
    
    for (x,y,w,h) in faces:
        crop_img=frame[y:y+h, x:x+w, :]
        resized_img=cv2.resize(crop_img, (50,50))
        if len(faces_data) < 100 and i % 10 == 0:
            faces_data.append(resized_img)
        i=i+1
        
        # Display progress
        progress = len(faces_data)
        cv2.putText(frame, f"Captured: {progress}/100", (50, 50), cv2.FONT_HERSHEY_COMPLEX, 1, (0,255,0), 2)
        cv2.putText(frame, name, (x, y-10), cv2.FONT_HERSHEY_COMPLEX, 0.7, (0,255,0), 2)
        cv2.rectangle(frame, (x,y), (x+w, y+h), (0,255,0), 2)
    
    if len(faces) == 0:
        cv2.putText(frame, "No face detected!", (50, 50), cv2.FONT_HERSHEY_COMPLEX, 1, (0,0,255), 2)
    
    cv2.imshow("Add Face to Database - Press 'q' to finish", frame)
    k=cv2.waitKey(1)
    if k==ord('q') or len(faces_data) >= 100:
        break

video.release()
cv2.destroyAllWindows()

if len(faces_data) < 10:
    print(f"\nError: Only {len(faces_data)} images captured. Need at least 10 images.")
    print("Please run the script again and capture more images.")
    exit(1)

print(f"\nSuccessfully captured {len(faces_data)} images!")
print("Saving to database...")

faces_data=np.asarray(faces_data)
num_images = len(faces_data)
faces_data=faces_data.reshape(num_images, -1)

# Normalize face data for better recognition
faces_data = faces_data.astype(np.float32)
# Normalize to 0-1 range
faces_data = (faces_data - faces_data.min()) / (faces_data.max() - faces_data.min() + 1e-8)

# Save names and faces data
if 'names.pkl' not in os.listdir('data/'):
    names=[name] * num_images
    with open('data/names.pkl', 'wb') as f:
        pickle.dump(names, f)
    print(f"Created new database with {num_images} images for {name}")
else:
    with open('data/names.pkl', 'rb') as f:
        names=pickle.load(f)
    names=names+[name] * num_images
    with open('data/names.pkl', 'wb') as f:
        pickle.dump(names, f)
    print(f"Added {num_images} images for {name} to existing database")

if 'faces_data.pkl' not in os.listdir('data/'):
    with open('data/faces_data.pkl', 'wb') as f:
        pickle.dump(faces_data, f)
else:
    with open('data/faces_data.pkl', 'rb') as f:
        faces=pickle.load(f)
    faces=np.append(faces, faces_data, axis=0)
    with open('data/faces_data.pkl', 'wb') as f:
        pickle.dump(faces, f)

print(f"\n✓ Successfully added {name} to the face recognition database!")
print(f"Total images in database: {len(names)}")
print("\nYou can now run 'python test.py' to test face recognition.")