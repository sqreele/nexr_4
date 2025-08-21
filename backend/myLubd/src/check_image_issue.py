#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.insert(0, '/app/src')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myLubd.settings')
django.setup()

from myappLubd.models import JobImage
from django.conf import settings

# Check for the specific image
job_images = JobImage.objects.filter(image__icontains='248198_0')

print(f"Found {job_images.count()} JobImage record(s) containing '248198_0'")

for ji in job_images:
    print(f"\nJobImage ID: {ji.id}")
    print(f"Image field value: {ji.image}")
    print(f"Image name: {ji.image.name if ji.image else 'None'}")
    print(f"Image URL: {ji.image.url if ji.image else 'None'}")
    
    if ji.image:
        # Check if file exists on disk
        full_path = os.path.join(settings.MEDIA_ROOT, ji.image.name)
        exists = os.path.exists(full_path)
        print(f"Full path: {full_path}")
        print(f"File exists: {exists}")
        
        # Check what files actually exist in the directory
        if ji.image.name:
            dir_path = os.path.dirname(full_path)
            if os.path.exists(dir_path):
                files = os.listdir(dir_path)
                matching_files = [f for f in files if '248198_0' in f]
                print(f"Files in directory containing '248198_0': {matching_files}")
                
# Also check the actual media directory
media_path = '/app/media/maintenance_job_images/2025/08/'
if os.path.exists(media_path):
    files = os.listdir(media_path)
    print(f"\nAll files in {media_path}:")
    for f in files:
        if '248198' in f:
            print(f"  - {f}")