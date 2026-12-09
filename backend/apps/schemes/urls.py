
from django.urls import path
from . import views

urlpatterns = [
    path('', views.scheme_list, name='scheme_list'),
]
