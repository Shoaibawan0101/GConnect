
from django.urls import path
from . import views

urlpatterns = [
    path('', views.saved_scheme_list, name='saved_scheme_list'),
    path('save/<int:scheme_id>/', views.save_scheme, name='save_scheme'),
    path(
        'remove/<int:saved_scheme_id>/',
        views.remove_saved_scheme,
        name='remove_saved_scheme'
    ),
]
