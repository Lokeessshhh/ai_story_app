# ai_story_app/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('storygen.urls')),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # Also serve generated_stories folder
    urlpatterns += static('generated_stories/', document_root='generated_stories/')
    # Serve generated images
    urlpatterns += static('media/', document_root='media/')