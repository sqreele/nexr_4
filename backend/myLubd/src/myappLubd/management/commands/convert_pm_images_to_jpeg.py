from django.core.management.base import BaseCommand
from django.conf import settings
import os
from PIL import Image
from io import BytesIO
from myappLubd.models import PreventiveMaintenance
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Convert existing WebP images in PreventiveMaintenance to JPEG and populate jpeg_path fields'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force conversion even if jpeg_path already exists',
        )

    def handle(self, *args, **options):
        self.stdout.write('Starting preventive maintenance image conversion...')
        
        # Get all PreventiveMaintenance records
        pm_records = PreventiveMaintenance.objects.all()
        total_records = pm_records.count()
        
        if total_records == 0:
            self.stdout.write(self.style.WARNING('No PreventiveMaintenance records found'))
            return
        
        self.stdout.write(f'Found {total_records} PreventiveMaintenance records')
        
        converted_count = 0
        skipped_count = 0
        error_count = 0
        
        for pm_record in pm_records:
            try:
                # Process before_image if it exists
                if pm_record.before_image:
                    if not pm_record.before_image_jpeg_path or options['force']:
                        jpeg_path = self.convert_image_to_jpeg(
                            pm_record.before_image, 
                            'maintenance_pm_images',
                            f'before_{pm_record.pm_id}'
                        )
                        if jpeg_path:
                            pm_record.before_image_jpeg_path = jpeg_path
                            converted_count += 1
                            self.stdout.write(f'Converted before_image for PM {pm_record.pm_id}: {jpeg_path}')
                    else:
                        self.stdout.write(f'Skipping before_image for PM {pm_record.pm_id}: JPEG path already exists')
                        skipped_count += 1
                
                # Process after_image if it exists
                if pm_record.after_image:
                    if not pm_record.after_image_jpeg_path or options['force']:
                        jpeg_path = self.convert_image_to_jpeg(
                            pm_record.after_image, 
                            'maintenance_pm_images',
                            f'after_{pm_record.pm_id}'
                        )
                        if jpeg_path:
                            pm_record.after_image_jpeg_path = jpeg_path
                            converted_count += 1
                            self.stdout.write(f'Converted after_image for PM {pm_record.pm_id}: {jpeg_path}')
                    else:
                        self.stdout.write(f'Skipping after_image for PM {pm_record.pm_id}: JPEG path already exists')
                        skipped_count += 1
                
                # Save the record if any changes were made
                if pm_record.before_image_jpeg_path or pm_record.after_image_jpeg_path:
                    pm_record.save(update_fields=['before_image_jpeg_path', 'after_image_jpeg_path'])
                    
            except Exception as e:
                error_count += 1
                self.stdout.write(
                    self.style.ERROR(f'Error processing PM {pm_record.pm_id}: {str(e)}')
                )
                logger.error(f'Error processing PM {pm_record.pm_id}: {str(e)}')
        
        # Summary
        self.stdout.write('\n' + '='*50)
        self.stdout.write('PREVENTIVE MAINTENANCE IMAGE CONVERSION SUMMARY:')
        self.stdout.write(f'Total PM records: {total_records}')
        self.stdout.write(f'Images converted: {converted_count}')
        self.stdout.write(f'Images skipped: {skipped_count}')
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

    def convert_image_to_jpeg(self, image_field, upload_dir, base_name):
        """Convert an image to JPEG format and return the path"""
        try:
            # Get the image path
            image_path = image_field.path
            
            if not os.path.exists(image_path):
                self.stdout.write(f'Warning: Image file not found at {image_path}')
                return None
            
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
                
                # Generate JPEG filename
                jpeg_filename = f"{base_name}.jpg"
                jpeg_path = os.path.join(upload_dir, jpeg_filename)
                full_jpeg_path = os.path.join(settings.MEDIA_ROOT, jpeg_path)
                
                # Ensure directory exists
                os.makedirs(os.path.dirname(full_jpeg_path), exist_ok=True)
                
                # Save JPEG with high quality
                img.save(full_jpeg_path, 'JPEG', quality=85, optimize=True)
                
                return jpeg_path
                
        except Exception as e:
            self.stdout.write(f'Error converting image: {str(e)}')
            logger.error(f'Error converting image: {str(e)}')
            return None
