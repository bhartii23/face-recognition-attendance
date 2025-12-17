import streamlit as st
import pandas as pd
import os
import pickle
from datetime import datetime, timedelta
import glob

# Page configuration
st.set_page_config(
    page_title="Face Recognition Attendance System",
    page_icon="👤",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar Navigation
st.sidebar.title("📋 Navigation")
page = st.sidebar.selectbox(
    "Choose a page",
    ["🏠 Dashboard", "📊 Attendance Records", "📈 Statistics", "👥 Manage Database", "ℹ️ About"]
)

# Helper Functions
def get_today_attendance():
    """Get today's attendance records"""
    today = datetime.now().strftime("%d-%m-%Y")
    file_path = f"Attendance/Attendance_{today}.csv"
    if os.path.exists(file_path):
        try:
            df = pd.read_csv(file_path)
            return df
        except:
            return pd.DataFrame()
    return pd.DataFrame()

def get_all_attendance_files():
    """Get all attendance CSV files"""
    files = glob.glob("Attendance/Attendance_*.csv")
    return sorted(files, reverse=True)

def get_database_info():
    """Get information about the face database"""
    info = {
        'total_faces': 0,
        'total_names': 0,
        'unique_names': [],
        'names_count': {}
    }
    
    if os.path.exists('data/names.pkl'):
        try:
            with open('data/names.pkl', 'rb') as f:
                names = pickle.load(f)
            info['total_names'] = len(names)
            info['unique_names'] = list(set(names))
            for name in names:
                info['names_count'][name] = info['names_count'].get(name, 0) + 1
        except:
            pass
    
    if os.path.exists('data/faces_data.pkl'):
        try:
            with open('data/faces_data.pkl', 'rb') as f:
                faces = pickle.load(f)
            info['total_faces'] = len(faces)
        except:
            pass
    
    return info

# Dashboard Page
if page == "🏠 Dashboard":
    st.markdown('<div class="main-header">👤 Face Recognition Attendance System</div>', unsafe_allow_html=True)
    
    # Get today's attendance
    today_df = get_today_attendance()
    db_info = get_database_info()
    
    # Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Today's Attendance", len(today_df))
    
    with col2:
        st.metric("Total Registered", len(db_info['unique_names']))
    
    with col3:
        st.metric("Total Face Samples", db_info['total_faces'])
    
    with col4:
        all_files = get_all_attendance_files()
        st.metric("Total Records", len(all_files))
    
    st.markdown("---")
    
    # Today's Attendance Table
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📋 Today's Attendance Records")
        if not today_df.empty:
            # Format the dataframe for better display
            display_df = today_df.copy()
            if 'TIME' in display_df.columns:
                display_df['TIME'] = pd.to_datetime(display_df['TIME'], format='%H:%M-%S', errors='coerce').dt.strftime('%H:%M:%S')
            st.dataframe(display_df, use_container_width=True, height=400)
            
            # Download button
            csv = today_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Today's Attendance",
                data=csv,
                file_name=f"attendance_{datetime.now().strftime('%d-%m-%Y')}.csv",
                mime="text/csv"
            )
        else:
            st.info("No attendance records for today yet.")
    
    with col2:
        st.subheader("👥 Registered Users")
        if db_info['unique_names']:
            for name in db_info['unique_names']:
                count = db_info['names_count'].get(name, 0)
                st.write(f"**{name}** - {count} samples")
        else:
            st.warning("No users registered yet.")
        
        st.markdown("---")
        st.subheader("⚡ Quick Actions")
        st.info("""
        **To add a new face:**
        1. Run: `python add_faces.py`
        2. Enter the person's name
        3. Capture 100 face images
        
        **To mark attendance:**
        1. Run: `python test.py`
        2. Face the camera
        3. Attendance is marked automatically
        """)

# Attendance Records Page
elif page == "📊 Attendance Records":
    st.title("📊 Attendance Records")
    
    # Date selector
    all_files = get_all_attendance_files()
    if all_files:
        # Extract dates from filenames
        dates = []
        for file in all_files:
            date_str = file.split("Attendance_")[1].replace(".csv", "")
            try:
                date_obj = datetime.strptime(date_str, "%d-%m-%Y")
                dates.append((date_str, date_obj))
            except:
                pass
        
        dates.sort(key=lambda x: x[1], reverse=True)
        selected_date = st.selectbox("Select Date", [d[0] for d in dates])
        
        # Load selected date's attendance
        file_path = f"Attendance/Attendance_{selected_date}.csv"
        if os.path.exists(file_path):
            df = pd.read_csv(file_path)
            
            if not df.empty:
                # Statistics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Entries", len(df))
                with col2:
                    unique_people = df['NAME'].nunique() if 'NAME' in df.columns else 0
                    st.metric("Unique People", unique_people)
                with col3:
                    if 'TIME' in df.columns:
                        df['TIME'] = pd.to_datetime(df['TIME'], format='%H:%M-%S', errors='coerce')
                        first_entry = df['TIME'].min()
                        last_entry = df['TIME'].max()
                        if pd.notna(first_entry) and pd.notna(last_entry):
                            duration = last_entry - first_entry
                            st.metric("Duration", f"{duration}")
                
                # Display table
                st.subheader(f"Attendance for {selected_date}")
                display_df = df.copy()
                if 'TIME' in display_df.columns:
                    display_df['TIME'] = pd.to_datetime(display_df['TIME'], format='%H:%M-%S', errors='coerce').dt.strftime('%H:%M:%S')
                st.dataframe(display_df, use_container_width=True)
                
                # Download button
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download CSV",
                    data=csv,
                    file_name=f"attendance_{selected_date}.csv",
                    mime="text/csv"
                )
            else:
                st.warning("No records found for this date.")
        else:
            st.error("File not found.")
    else:
        st.info("No attendance records found.")

# Statistics Page
elif page == "📈 Statistics":
    st.title("📈 Attendance Statistics")
    
    all_files = get_all_attendance_files()
    
    if all_files:
        # Load all attendance data
        all_data = []
        for file in all_files:
            try:
                df = pd.read_csv(file)
                date_str = file.split("Attendance_")[1].replace(".csv", "")
                df['DATE'] = date_str
                all_data.append(df)
            except:
                pass
        
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            
            # Overall Statistics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Records", len(combined_df))
            with col2:
                unique_people = combined_df['NAME'].nunique() if 'NAME' in combined_df.columns else 0
                st.metric("Unique People", unique_people)
            with col3:
                unique_dates = combined_df['DATE'].nunique() if 'DATE' in combined_df.columns else 0
                st.metric("Days Recorded", unique_dates)
            with col4:
                if 'NAME' in combined_df.columns:
                    most_frequent = combined_df['NAME'].value_counts().index[0] if len(combined_df) > 0 else "N/A"
                    st.metric("Most Frequent", most_frequent)
            
            st.markdown("---")
            
            # Charts
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Attendance by Person")
                if 'NAME' in combined_df.columns:
                    person_counts = combined_df['NAME'].value_counts()
                    st.bar_chart(person_counts)
            
            with col2:
                st.subheader("Attendance by Date")
                if 'DATE' in combined_df.columns:
                    date_counts = combined_df['DATE'].value_counts().sort_index()
                    st.line_chart(date_counts)
            
            # Detailed table
            st.subheader("All Attendance Records")
            st.dataframe(combined_df, use_container_width=True, height=300)
        else:
            st.warning("Could not load attendance data.")
    else:
        st.info("No attendance records available for statistics.")

# Manage Database Page
elif page == "👥 Manage Database":
    st.title("👥 Manage Face Database")
    
    db_info = get_database_info()
    
    # Database Info
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Database Information")
        st.metric("Total Face Samples", db_info['total_faces'])
        st.metric("Total Name Entries", db_info['total_names'])
        st.metric("Unique People", len(db_info['unique_names']))
    
    with col2:
        st.subheader("👤 Registered Users")
        if db_info['unique_names']:
            for name in db_info['unique_names']:
                count = db_info['names_count'].get(name, 0)
                st.write(f"**{name}**: {count} face samples")
        else:
            st.warning("No users registered.")
    
    st.markdown("---")
    
    # Instructions
    st.subheader("📝 How to Manage Database")
    
    st.info("""
    **To Add a New Face:**
    1. Open terminal/command prompt
    2. Navigate to project directory
    3. Run: `python add_faces.py`
    4. Enter the person's name when prompted
    5. Position face in front of camera
    6. Wait for 100 images to be captured (or press 'q' to finish early)
    
    **To Rebuild Database:**
    1. Run: `python rebuild_database.py`
    2. Type 'yes' to clear database
    3. Add faces again using `add_faces.py`
    
    **To Check Database:**
    Run: `python check_database.py`
    """)
    
    # Database status
    st.subheader("🔍 Database Status")
    if db_info['total_faces'] == db_info['total_names']:
        st.success("✅ Database is consistent - Face samples match name entries")
    else:
        st.error(f"⚠️ Database mismatch - Faces: {db_info['total_faces']}, Names: {db_info['total_names']}")
        st.info("Run `python rebuild_database.py` to fix this issue.")

# About Page
elif page == "ℹ️ About":
    st.title("ℹ️ About This System")
    
    st.markdown("""
    ## Face Recognition Attendance System
    
    A Python-based attendance system that uses face recognition technology to automatically mark attendance.
    
    ### Features:
    - ✅ Automatic face recognition using KNN classifier
    - ✅ Real-time attendance marking
    - ✅ Web-based dashboard for viewing records
    - ✅ Statistics and analytics
    - ✅ CSV export functionality
    
    ### Technology Stack:
    - **Python** - Core programming language
    - **OpenCV** - Face detection and image processing
    - **scikit-learn** - Machine learning (KNN classifier)
    - **Streamlit** - Web interface
    - **Pandas** - Data processing
    
    ### How It Works:
    1. **Registration**: Add faces to the database using `add_faces.py`
    2. **Recognition**: Run `test.py` to start face recognition
    3. **Attendance**: System automatically marks attendance when recognized faces appear
    4. **Viewing**: Use this web interface to view and analyze attendance records
    
    ### Usage:
    - **Add Face**: `python add_faces.py`
    - **Mark Attendance**: `python test.py`
    - **View Dashboard**: `streamlit run app.py`
    
    ### Requirements:
    - Webcam/Camera
    - Python 3.7+
    - Good lighting conditions
    
    ---
    **Developed with ❤️ for efficient attendance management**
    """)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("**Face Recognition Attendance System**")
st.sidebar.markdown("Version 1.0")
