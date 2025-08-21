from django.core.management.base import BaseCommand
from django.conf import settings
from myappLubd.models import JobImage
import os
from pathlib import Path
from django.utils import timezone


class Command(BaseCommand):
    help = "Ensure JobImage.jpeg_path points to a real file path, fixing entries that only contain the filename."

    def handle(self, *args, **options):
        fixed_count = 0
        checked_count = 0

        for job_image in JobImage.objects.all():
            checked_count += 1
            if not job_image.jpeg_path:
                continue

            # If the stored jpeg_path has no directory, try to infer it from the original image path
            if os.path.basename(job_image.jpeg_path) == job_image.jpeg_path:
                original_path = job_image.image.name if job_image.image else None
                if not original_path:
                    continue

                directory = os.path.dirname(original_path)
                candidate = os.path.join(directory, job_image.jpeg_path)
                full_candidate = os.path.join(settings.MEDIA_ROOT, candidate)
                if os.path.exists(full_candidate):
                    job_image.jpeg_path = candidate
                    job_image.save(update_fields=["jpeg_path"]) 
                    fixed_count += 1
                    continue

            # If jpeg file does not exist at stored path, attempt to construct alongside original image
            full_path = os.path.join(settings.MEDIA_ROOT, job_image.jpeg_path)
            if not os.path.exists(full_path):
                original_path = job_image.image.name if job_image.image else None
                if original_path:
                    directory = os.path.dirname(original_path)
                    filename = os.path.basename(job_image.jpeg_path)
                    candidate = os.path.join(directory, filename)
                    full_candidate = os.path.join(settings.MEDIA_ROOT, candidate)
                    if os.path.exists(full_candidate):
                        job_image.jpeg_path = candidate
                        job_image.save(update_fields=["jpeg_path"]) 
                        fixed_count += 1

        self.stdout.write(self.style.SUCCESS(f"Checked {checked_count} JobImage rows, fixed {fixed_count} jpeg_path values"))

