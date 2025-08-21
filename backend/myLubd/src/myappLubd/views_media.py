import os
import re
from django.http import HttpResponse, Http404
from django.conf import settings
from django.views.static import serve
from django.views.decorators.cache import cache_control

@cache_control(max_age=86400)  # Cache for 1 day
def serve_media_with_fallback(request, path):
    """
    Serve media files with fallback logic for missing Django suffixes.
    
    This view attempts to serve the requested file, but if it's not found
    and appears to have a Django-style suffix, it tries to serve the file
    without the suffix.
    """
    # First try to serve the file as requested
    full_path = os.path.join(settings.MEDIA_ROOT, path)
    
    if os.path.exists(full_path):
        return serve(request, path, document_root=settings.MEDIA_ROOT)
    
    # If not found, check if this looks like a Django-suffixed filename
    basename = os.path.basename(path)
    match = re.match(r'^(.+?)_[a-zA-Z0-9]{7}(\.[a-zA-Z]+)$', basename)
    
    if match:
        # Try the filename without the suffix
        original_name = match.group(1) + match.group(2)
        original_path = os.path.join(os.path.dirname(path), original_name)
        full_original_path = os.path.join(settings.MEDIA_ROOT, original_path)
        
        if os.path.exists(full_original_path):
            # Serve the file without the suffix
            return serve(request, original_path, document_root=settings.MEDIA_ROOT)
    
    # If nothing found, raise 404
    raise Http404("Media file not found")