#!/usr/bin/env python
"""
Quick fix for the specific image file issue with 248198_0_GADBz2C.jpg
"""
import os
import shutil

# Define paths
source_file = "/app/media/maintenance_job_images/2025/08/248198_0.jpg"
target_file = "/app/media/maintenance_job_images/2025/08/248198_0_GADBz2C.jpg"

# Check if source exists and target doesn't
if os.path.exists(source_file) and not os.path.exists(target_file):
    try:
        # Copy the file with the expected name
        shutil.copy2(source_file, target_file)
        print(f"✓ Successfully created: {target_file}")
        print(f"  Copied from: {source_file}")
    except Exception as e:
        print(f"✗ Error: {e}")
else:
    if not os.path.exists(source_file):
        print(f"✗ Source file not found: {source_file}")
    if os.path.exists(target_file):
        print(f"✓ Target file already exists: {target_file}")