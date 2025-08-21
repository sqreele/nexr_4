from django.core.management.base import BaseCommand
from myappLubd.models import JobImage
import os
from django.conf import settings

class Command(BaseCommand):
    help = 'Check media files and database records for JobImage'

    def handle(self, *args, **options):
        # Check for the specific image
        job_images = JobImage.objects.filter(image__icontains='248198_0')
        
        self.stdout.write(f"Found {job_images.count()} JobImage record(s) containing '248198_0'")
        
        for ji in job_images:
            self.stdout.write(f"\nJobImage ID: {ji.id}")
            self.stdout.write(f"Image field value: {ji.image}")
            self.stdout.write(f"Image name: {ji.image.name if ji.image else 'None'}")
            self.stdout.write(f"Image URL: {ji.image.url if ji.image else 'None'}")
            
            if ji.image:
                # Check if file exists on disk
                full_path = os.path.join(settings.MEDIA_ROOT, ji.image.name)
                exists = os.path.exists(full_path)
                self.stdout.write(f"Full path: {full_path}")
                self.stdout.write(f"File exists: {exists}")
                
                # Check what files actually exist in the directory
                if ji.image.name:
                    dir_path = os.path.dirname(full_path)
                    if os.path.exists(dir_path):
                        files = os.listdir(dir_path)
                        matching_files = [f for f in files if '248198_0' in f]
                        self.stdout.write(f"Matching files in directory: {matching_files}")