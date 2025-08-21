from django.core.management.base import BaseCommand
from django.conf import settings
from myappLubd.models import JobImage
from pathlib import Path
import os


class Command(BaseCommand):
    help = (
        "Generate missing JPEG derivatives for JobImage records and store them "
        "alongside the original file (maintenance_job_images/YYYY/MM/<name>.jpg)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Regenerate JPEG even if a file already exists at the target path.",
        )

    def handle(self, *args, **options):
        force: bool = options.get("force", False)
        processed = 0
        skipped = 0
        regenerated = 0

        for job_image in JobImage.objects.all():
            if not job_image.image:
                skipped += 1
                continue

            # If original is already JPEG, skip unless force
            original_name = job_image.image.name
            if not original_name:
                skipped += 1
                continue

            base_name = Path(original_name).stem
            # Determine upload directory as Django would for this instance
            resolved_path = job_image.image.field.generate_filename(job_image, os.path.basename(original_name))
            upload_directory = os.path.dirname(resolved_path)

            # Target JPEG path
            jpeg_filename = f"{base_name}.jpg"
            jpeg_rel_path = os.path.join(upload_directory, jpeg_filename)
            jpeg_abs_path = os.path.join(settings.MEDIA_ROOT, jpeg_rel_path)

            if os.path.exists(jpeg_abs_path) and not force:
                skipped += 1
                # Ensure DB points to the correct path if field exists but is different
                if getattr(job_image, "jpeg_path", None) and job_image.jpeg_path != jpeg_rel_path:
                    job_image.jpeg_path = jpeg_rel_path
                    job_image.save(update_fields=["jpeg_path"])  # type: ignore[attr-defined]
                continue

            try:
                # Use instance method to process into JPEG
                processed_images = job_image.process_image(job_image.image)
                if not processed_images or "jpeg" not in processed_images:
                    skipped += 1
                    continue

                os.makedirs(os.path.dirname(jpeg_abs_path), exist_ok=True)
                with open(jpeg_abs_path, "wb") as f:
                    f.write(processed_images["jpeg"].getvalue())

                # Update model field if present
                if hasattr(job_image, "jpeg_path"):
                    job_image.jpeg_path = jpeg_rel_path
                    job_image.save(update_fields=["jpeg_path"])  # type: ignore[attr-defined]

                regenerated += 1
            except Exception as exc:
                self.stdout.write(self.style.WARNING(f"Failed to process {original_name}: {exc}"))
                skipped += 1
            finally:
                processed += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Processed {processed} JobImage records: regenerated={regenerated}, skipped={skipped}"
            )
        )

