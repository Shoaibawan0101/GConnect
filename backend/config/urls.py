
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls')),
    path('profile/', include('apps.profiles.urls')),
    path('schemes/', include('apps.schemes.urls')),
]
