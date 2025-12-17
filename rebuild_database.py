"""
Script to help rebuild the face database if there are issues.
This will show you what's in the database and help you start fresh if needed.
"""

import pickle
import os
import numpy as np

print("=" * 60)
print("DATABASE REBUILDER")
print("=" * 60)

# Check current database
if os.path.exists('data/names.pkl'):
    with open('data/names.pkl', 'rb') as f:
        names = pickle.load(f)
    print(f"\nCurrent database has {len(names)} entries")
    
    unique_names = {}
    for name in names:
        unique_names[name] = unique_names.get(name, 0) + 1
    
    print("\nCurrent names in database:")
    for name, count in unique_names.items():
        print(f"  - {name}: {count} images")

response = input("\nDo you want to DELETE the current database and start fresh? (yes/no): ").strip().lower()

if response == 'yes':
    # Backup old files
    if os.path.exists('data/names.pkl'):
        os.rename('data/names.pkl', 'data/names.pkl.backup')
        print("✓ Backed up names.pkl to names.pkl.backup")
    
    if os.path.exists('data/faces_data.pkl'):
        os.rename('data/faces_data.pkl', 'data/faces_data.pkl.backup')
        print("✓ Backed up faces_data.pkl to faces_data.pkl.backup")
    
    if os.path.exists('data/faces.pkl'):
        os.rename('data/faces.pkl', 'data/faces.pkl.backup')
        print("✓ Backed up faces.pkl to faces.pkl.backup")
    
    print("\n✓ Database cleared!")
    print("\nNow run 'python add_faces.py' to add faces one by one.")
    print("Start with your face (bharti), then add others if needed.")
else:
    print("\nDatabase kept as is.")
    print("You can run 'python add_faces.py' to add more faces.")

print("\n" + "=" * 60)

