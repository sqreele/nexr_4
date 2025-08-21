# myLubd/urls.py (Project-level URLs)
"""
URL configuration for myLubd project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from myappLubd import views as app_views
from myappLubd.views_media import serve_media_with_fallback

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('myappLubd.urls')),
    path('api-auth/', include('rest_framework.urls')),
    path('health/', app_views.health_check, name='root_health_check'),
]

# Debug Toolbar
if settings.DEBUG:
    try:
        import debug_toolbar
        urlpatterns += [path('__debug__/', include(debug_toolbar.urls))]
    except ImportError:
        pass

# Serve media files with custom fallback logic
if settings.DEBUG:
    # In development, use our custom media handler with fallback
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve_media_with_fallback, name='media'),
    ]
else:
    # In production, use standard static serving (NGINX will handle it)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Serve static files
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
