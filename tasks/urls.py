from django.urls import path
import views

urlpatterns = [
    path('project/create/', views.create_project, name='project_create'),
    path('project/<int:pk>/', views.get_project, name='project_detail'),
    path('project/<int:pk>/', views.update_project, name='project_update')
]
