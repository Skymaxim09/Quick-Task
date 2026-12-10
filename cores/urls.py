from django.urls import path
from . import views

urlpatterns = [
    path('', views.test_config, name="test"),
    path('home', views.test_config, name="home")
]
