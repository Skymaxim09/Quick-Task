from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_redirect, name="test"),
    path('home', views.home, name="home")
]
