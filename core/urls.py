from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # This sends all homepage traffic to your feed app's URLs
    path('', include('feed.urls')), 
]