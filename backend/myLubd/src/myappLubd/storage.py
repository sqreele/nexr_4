import os
import re
from django.core.files.storage import FileSystemStorage
from django.conf import settings

class FlexibleFileSystemStorage(FileSystemStorage):
    """
    A custom storage backend that tries to find files even if the exact filename
    doesn't match (e.g., when Django's suffix is missing from the actual file).
    """
    
    def exists(self, name):
        """
        Check if a file exists, also checking for similar files without Django's suffix.
        """
        # First try the standard check
        if super().exists(name):
            return True
            
        # If not found, try to find a file without Django's suffix
        path = self.path(name)
        directory = os.path.dirname(path)
        basename = os.path.basename(name)
        
        # Check if this looks like a Django-suffixed filename
        match = re.match(r'^(.+?)_[a-zA-Z0-9]{7}(\.[a-zA-Z]+)$', basename)
        if match and os.path.exists(directory):
            # Try the original filename without suffix
            original_name = match.group(1) + match.group(2)
            original_path = os.path.join(directory, original_name)
            if os.path.exists(original_path):
                return True
                
        return False
    
    def _open(self, name, mode='rb'):
        """
        Open the file, trying alternative names if the exact file doesn't exist.
        """
        full_path = self.path(name)
        
        # If the file exists with the exact name, use it
        if os.path.exists(full_path):
            return super()._open(name, mode)
            
        # Try to find a file without Django's suffix
        directory = os.path.dirname(full_path)
        basename = os.path.basename(name)
        
        # Check if this looks like a Django-suffixed filename
        match = re.match(r'^(.+?)_[a-zA-Z0-9]{7}(\.[a-zA-Z]+)$', basename)
        if match and os.path.exists(directory):
            # Try the original filename without suffix
            original_name = match.group(1) + match.group(2)
            original_path = os.path.join(directory, original_name)
            if os.path.exists(original_path):
                # Open the file with the original name
                original_relative = os.path.join(os.path.dirname(name), original_name)
                return super()._open(original_relative, mode)
        
        # If nothing worked, fall back to the original behavior (will raise FileNotFoundError)
        return super()._open(name, mode)
    
    def url(self, name):
        """
        Return the URL for the file, checking if it exists first.
        """
        # If the file exists with its stored name, return the standard URL
        if self.exists(name):
            return super().url(name)
            
        # Try to find the actual file
        directory = os.path.dirname(self.path(name))
        basename = os.path.basename(name)
        
        # Check if this looks like a Django-suffixed filename
        match = re.match(r'^(.+?)_[a-zA-Z0-9]{7}(\.[a-zA-Z]+)$', basename)
        if match and os.path.exists(directory):
            # Try the original filename without suffix
            original_name = match.group(1) + match.group(2)
            original_path = os.path.join(directory, original_name)
            if os.path.exists(original_path):
                # Return URL for the actual file
                original_relative = os.path.join(os.path.dirname(name), original_name)
                return super().url(original_relative)
        
        # Fall back to the standard URL (may result in 404)
        return super().url(name)