# Face Recognition Attendance System

A Python-based face recognition attendance system that uses OpenCV and scikit-learn to recognize faces and mark attendance. The system includes a Streamlit web interface to view attendance records.

## Features

- ✅ Add faces to the database by capturing 100 face images
- ✅ Real-time face recognition using KNN classifier
- ✅ Automatic attendance marking with timestamps
- ✅ **Modern web interface** with multiple pages:
  - Dashboard with real-time metrics
  - Attendance records viewer with date selection
  - Statistics and analytics with charts
  - Database management interface
- ✅ CSV export functionality
- ✅ Text-to-speech notifications (Windows only)

## Prerequisites

- Python 3.7 or higher
- Webcam/Camera
- Windows OS (for text-to-speech feature)

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd face_recognition_project-main
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Step 1: Add Faces to Database

First, you need to add faces to the system. Run:

```bash
python add_faces.py
```

- Enter your name when prompted
- Position your face in front of the camera
- The system will capture 100 face images (you'll see a counter)
- Press 'q' to quit when done (or wait until 100 images are captured)

### Step 2: Run Face Recognition & Attendance

Run the main attendance recognition script:

```bash
python test.py
```

- The camera will open and start recognizing faces
- When a recognized face appears, press **'o'** to mark attendance
- The system will announce "Attendance Taken.." and save the entry
- Press **'q'** to quit

Attendance records are saved in CSV format in the `Attendance/` folder with the filename `Attendance_DD-MM-YYYY.csv`

### Step 3: View Attendance Records (Web Interface)

Run the Streamlit web application:

```bash
streamlit run app.py
```

The web interface includes:

#### 🏠 Dashboard
- Overview of today's attendance
- Quick metrics (total attendance, registered users, etc.)
- Today's attendance records with download option
- List of registered users

#### 📊 Attendance Records
- View attendance for any date
- Filter and search records
- Download attendance CSV files
- Statistics for each day

#### 📈 Statistics
- Overall attendance analytics
- Charts showing attendance by person and date
- Most frequent attendees
- Complete attendance history

#### 👥 Manage Database
- View registered users and face samples
- Database status and consistency checks
- Instructions for adding/managing faces

#### ℹ️ About
- System information and documentation
- Usage instructions
- Technology stack details

## Project Structure

```
face_recognition_project-main/
├── add_faces.py          # Script to add new faces to database
├── test.py               # Main face recognition and attendance script
├── app.py                # Streamlit web interface (enhanced)
├── check_database.py     # Utility to check database contents
├── rebuild_database.py   # Utility to rebuild database
├── requirements.txt      # Python dependencies
├── background.png        # Background image for camera display
├── data/
│   ├── faces_data.pkl   # Face data (generated after adding faces)
│   ├── names.pkl        # Names data (generated after adding faces)
│   └── haarcascade_frontalface_default.xml  # Haar cascade classifier
└── Attendance/           # Attendance CSV files (generated automatically)
```

## Notes

- Make sure you have good lighting when capturing faces
- Keep your face centered and visible in the camera frame
- The system needs at least one person's face data before running attendance recognition
- On non-Windows systems, you may need to comment out the `win32com.client` import in `test.py` if you encounter errors

## Troubleshooting

- **Camera not opening**: Make sure no other application is using your webcam
- **Module not found errors**: Make sure all dependencies are installed: `pip install -r requirements.txt`
- **File not found errors**: Ensure you're running scripts from the project root directory