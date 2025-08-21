#!/usr/bin/env python
"""
Script to fix media file naming mismatches between database and filesystem.
This script will either:
1. Update database records to match existing files, or
2. Rename files to match database records
"""
import os
import sys
import django
import shutil
from pathlib import Path

# Setup Django
sys.path.insert(0, '/app/src')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myLubd.settings')
django.setup()

from myappLubd.models import JobImage
from django.conf import settings
from django.core.files.storage import default_storage

def fix_media_files(dry_run=True):
    """
    Fix mismatched media files.
    
    Args:
        dry_run: If True, only report what would be done without making changes
    """
    print(f"{'DRY RUN MODE' if dry_run else 'FIXING FILES'}")
    print("-" * 50)
    
    issues_found = 0
    issues_fixed = 0
    
    # Check all JobImage records
    for job_image in JobImage.objects.all():
        if not job_image.image:
            continue
            
        db_filename = job_image.image.name
        expected_path = os.path.join(settings.MEDIA_ROOT, db_filename)
        
        # Check if the file exists with the expected name
        if not os.path.exists(expected_path):
            issues_found += 1
            print(f"\nIssue found with JobImage ID {job_image.id}:")
            print(f"  Database expects: {db_filename}")
            print(f"  Full path: {expected_path}")
            print(f"  File exists: False")
            
            # Try to find a matching file without the suffix
            dir_path = os.path.dirname(expected_path)
            base_name = os.path.basename(expected_path)
            
            # Remove Django's suffix pattern (e.g., _GADBz2C)
            # Pattern: filename_XXXXXXX.ext where X is alphanumeric
            import re
            match = re.match(r'^(.+?)_[a-zA-Z0-9]{7}(\.[a-zA-Z]+)$', base_name)
            
            if match and os.path.exists(dir_path):
                original_name = match.group(1) + match.group(2)
                possible_path = os.path.join(dir_path, original_name)
                
                if os.path.exists(possible_path):
                    print(f"  Found similar file: {original_name}")
                    
                    if not dry_run:
                        # Option 1: Rename the file to match database
                        try:
                            shutil.copy2(possible_path, expected_path)
                            print(f"  ✓ Created copy: {base_name}")
                            issues_fixed += 1
                        except Exception as e:
                            print(f"  ✗ Error creating copy: {e}")
                    else:
                        print(f"  Would create copy: {possible_path} -> {expected_path}")
                else:
                    # Look for any file with similar pattern
                    if os.path.exists(dir_path):
                        files = os.listdir(dir_path)
                        base_pattern = match.group(1)
                        similar_files = [f for f in files if f.startswith(base_pattern)]
                        if similar_files:
                            print(f"  Similar files in directory: {similar_files}")
    
    print(f"\n{'-' * 50}")
    print(f"Total issues found: {issues_found}")
    if not dry_run:
        print(f"Issues fixed: {issues_fixed}")
    else:
        print("Run with --fix to apply changes")
    
    return issues_found, issues_fixed

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Fix media file naming mismatches')
    parser.add_argument('--fix', action='store_true', help='Actually fix the issues (default is dry run)')
    args = parser.parse_args()
    
    fix_media_files(dry_run=not args.fix)

if __name__ == '__main__':
    main()