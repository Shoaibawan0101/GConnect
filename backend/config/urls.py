
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from apps.accounts import views as account_views


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', account_views.home_view, name='home'),

    path('accounts/', include('apps.accounts.urls')),
    path('profile/', include('apps.profiles.urls')),
    path('schemes/', include('apps.schemes.urls')),
    path('saved-schemes/', include('apps.saved_schemes.urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
