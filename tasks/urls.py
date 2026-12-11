from django.urls import path
from . import views

urlpatterns = [
    path('project/', views.get_project_list, name='project_list'),
    path('project/create/', views.create_project, name='project_create'),
    path('project/<int:pk>/', views.get_project, name='project_detail'),
    path('project/<int:pk>/update', views.update_project, name='project_update'),
    path('project/<int:pk>/delete', views.delete_project, name='project_delete'),
    path('project/<int:pk>/change/status', views.change_project_status, name='project_change_status'),
    path('project/<int:pk>/add/member', views.add_project_member, name='project_add_member'),
    path('project/<int:pk>/remove/<str:username>', views.remove_project_member, name='project_remove_member'),

    #Tasks URLs below (task/...)
]
