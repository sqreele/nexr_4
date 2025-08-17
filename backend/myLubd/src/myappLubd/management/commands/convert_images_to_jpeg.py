from django.core.management.base import BaseCommand
from django.conf import settings
import os
from PIL import Image
from io import BytesIO
from myappLubd.models import JobImage
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Convert existing WebP images to JPEG and populate jpeg_path field'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force conversion even if jpeg_path already exists',
        )

    def handle(self, *args, **options):
        self.stdout.write('Starting image conversion...')
        
        # Get all JobImage records
        job_images = JobImage.objects.all()
        total_images = job_images.count()
        
        if total_images == 0:
            self.stdout.write(self.style.WARNING('No JobImage records found'))
            return
        
        self.stdout.write(f'Found {total_images} JobImage records')
        
        converted_count = 0
        skipped_count = 0
        error_count = 0
        
        for job_image in job_images:
            try:
                # Check if image file exists
                if not job_image.image:
                    self.stdout.write(f'Skipping JobImage {job_image.id}: No image file')
                    skipped_count += 1
                    continue
                
                # Check if jpeg_path already exists (unless --force is used)
                if job_image.jpeg_path and not options['force']:
                    self.stdout.write(f'Skipping JobImage {job_image.id}: JPEG path already exists')
                    skipped_count += 1
                    continue
                
                # Get the image path
                image_path = job_image.image.path
                
                if not os.path.exists(image_path):
                    self.stdout.write(f'Skipping JobImage {job_image.id}: Image file not found at {image_path}')
                    skipped_count += 1
                    continue
                
                # Open and convert the image
                with Image.open(image_path) as img:
                    # Convert to RGB if necessary (for PNG with transparency)
                    if img.mode in ('RGBA', 'LA', 'P'):
                        # Create white background
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                        img = background
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    # Save as JPEG
                    jpeg_filename = f"{os.path.splitext(os.path.basename(image_path))[0]}.jpg"
                    jpeg_path = os.path.join('maintenance_job_images', jpeg_filename)
                    full_jpeg_path = os.path.join(settings.MEDIA_ROOT, jpeg_path)
                    
                    # Ensure directory exists
                    os.makedirs(os.path.dirname(full_jpeg_path), exist_ok=True)
                    
                    # Save JPEG with high quality
                    img.save(full_jpeg_path, 'JPEG', quality=85, optimize=True)
                    
                    # Update the model
                    job_image.jpeg_path = jpeg_path
                    job_image.save(update_fields=['jpeg_path'])
                    
                    converted_count += 1
                    self.stdout.write(f'Converted JobImage {job_image.id}: {jpeg_path}')
                    
            except Exception as e:
                error_count += 1
                self.stdout.write(
                    self.style.ERROR(f'Error converting JobImage {job_image.id}: {str(e)}')
                )
                logger.error(f'Error converting JobImage {job_image.id}: {str(e)}')
        
        # Summary
        self.stdout.write('\n' + '='*50)
        self.stdout.write('CONVERSION SUMMARY:')
        self.stdout.write(f'Total images: {total_images}')
        self.stdout.write(f'Converted: {converted_count}')
        self.stdout.write(f'Skipped: {skipped_count}')
        self.stdout.write(f'Errors: {error_count}')
        self.stdout.write('='*50)
        
        if converted_count > 0:
            self.stdout.write(
                self.style.SUCCESS(f'Successfully converted {converted_count} images to JPEG!')
            )
        if error_count > 0:
            self.stdout.write(
                self.style.WARNING(f'{error_count} images had conversion errors')
            )
