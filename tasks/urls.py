from django.urls import path
from . import views
from . import views_task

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
    path('project/<int:project_pk>/task/create/', views_task.create_task, name='task_create'),
    path('project/<int:project_pk>/task/<int:pk>/', views_task.get_task, name='task_detail'),
    path(
        'project/<int:project_pk>/task/<int:pk>/update', 
        views_task.update_task, name='task_update'
    ),
    path(
        'project/<int:project_pk>/task/<int:pk>/delete',
        views_task.delete_task, name='task_detele'
    ),
    path(
        'project/<int:project_pk>/task/<int:pk>/change/status',
        views_task.change_task_status, name='task_change_status'
    ),
    path(
        'project/<int:project_pk>/task/<int:pk>/change/priority',
        views_task.change_task_priority, name='task_change_priority'
    ),
]
