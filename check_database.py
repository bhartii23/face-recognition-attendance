import pickle
import os
import numpy as np

print("=" * 60)
print("DATABASE CHECKER")
print("=" * 60)

# Check names
if os.path.exists('data/names.pkl'):
    with open('data/names.pkl', 'rb') as f:
        names = pickle.load(f)
    print(f"\n✓ Found names.pkl")
    print(f"  Total name entries: {len(names)}")
    
    # Count unique names
    unique_names = {}
    for name in names:
        unique_names[name] = unique_names.get(name, 0) + 1
    
    print(f"  Unique names in database:")
    for name, count in unique_names.items():
        print(f"    - {name}: {count} images")
else:
    print("\n✗ names.pkl not found!")

# Check faces_data.pkl
if os.path.exists('data/faces_data.pkl'):
    with open('data/faces_data.pkl', 'rb') as f:
        faces = pickle.load(f)
    print(f"\n✓ Found faces_data.pkl")
    print(f"  Total face samples: {len(faces)}")
    print(f"  Face data shape: {faces.shape}")
else:
    print("\n✗ faces_data.pkl not found!")

# Check faces.pkl (old format)
if os.path.exists('data/faces.pkl'):
    with open('data/faces.pkl', 'rb') as f:
        faces_old = pickle.load(f)
    print(f"\n✓ Found faces.pkl (old format)")
    print(f"  Total face samples: {len(faces_old)}")
    print(f"  Face data shape: {faces_old.shape}")
    print("  ⚠ Note: This file might be outdated. Consider using faces_data.pkl")
else:
    print("\n✗ faces.pkl not found (this is OK if using faces_data.pkl)")

# Check if counts match
if os.path.exists('data/names.pkl') and os.path.exists('data/faces_data.pkl'):
    if len(names) != len(faces):
        print(f"\n⚠ WARNING: Mismatch detected!")
        print(f"   Names: {len(names)}, Faces: {len(faces)}")
        print(f"   Difference: {abs(len(names) - len(faces))}")
    else:
        print(f"\n✓ Database is consistent: {len(names)} names match {len(faces)} faces")

print("\n" + "=" * 60)

