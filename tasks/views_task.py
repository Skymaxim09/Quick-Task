from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction, DatabaseError, OperationalError
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .models import Task, Project
from .forms import TaskForm, TaskStatusForm, TaskPriorityForm

import logging

logger = logging.getLogger(__name__) # Logging, this log in terminal where runserver

def get_user_project(user, pk):
    qs = Project.objects.filter(
        Q(project_owner=user) | Q(member=user)
    ).distinct()
    return get_object_or_404(qs.select_related('project_owner'), pk=pk)

@login_required
def create_task(request, project_pk):
    # Get project to make FK, Only project's member can create task in this project
    project = get_user_project(request.user, project_pk) 
    form = TaskForm(request.POST or None)
    
    if request.method == 'POST' and form.is_valid():
        try:
            task = form.save(commit=False) # Save into python objects, not save in db
            task.owner = request.user # FK user
            task.project = project # FK project
            task.save() # Save in db
            
            messages.success(request, 'Tạo tác vụ thành công.')
            return redirect('project_detail', pk=project_pk)
        except DatabaseError:
            logger.exception('Lỗi khi tạo tác vụ ở project %s', project_pk)
            form.add_error(None, 'Đã có lỗi xảy ra, vui lòng thử lại.')
    
    return render(request, 'task/task_create.html', {'form': form})

@login_required
def get_task(request, project_pk, pk):
    project = get_user_project(request.user, project_pk)
    task = get_object_or_404(
        project.tasks.select_related('owner'),
        pk=pk
    )
    
    return render(request, 'task/task_detail.html', {
        'project': project, 'task': task
    })
    
@login_required
def update_task(request, project_pk, pk):
    project = get_user_project(request.user, project_pk)
    if request.method == 'POST':
        try:
            with transaction.atomic():
                task = get_object_or_404(
                    project.tasks.select_for_update(nowait=True),
                    pk=pk, owner=request.user
                )
                form = TaskForm(request.POST, instance=task)
                
                if not form.is_valid():
                    return render(request, 'task/task_update.html', {
                        'form': form, 'project': project
                    })
                
                if form.has_changed():
                    task.save(update_fields=[*form.changed_data, 'updated_at'])
                    messages.success(request, 'Đã cập nhật tác vụ thành công.')
                return redirect('task_detail', project_pk, pk)
            
        except OperationalError:
            logger.exception('Nhiều request chỉnh sửa cùng lúc ở task %s.', pk)
            messages.warning(request, 'Tác vụ đang được chỉnh sửa, vui lòng chờ và thử lại sau.')
            return redirect('task_update', project_pk, pk)
        
        except DatabaseError:
            logger.exception('Lỗi khi chỉnh sửa task %s.', pk)
            messages.error(request, 'Đã xảy ra lỗi khi cập nhật tác vụ.')
            return redirect('task_update', project_pk, pk)
    
    task = get_object_or_404(project.tasks, pk=pk, owner=request.user)
    form = TaskForm(instance=task)
    return render(request, 'task/task_update.html', {
        'form': form, 'project': project
    })
    
@login_required
@require_POST
def delete_task(request, project_pk, pk):
    project = get_user_project(request.user, project_pk)
    task = get_object_or_404(project.tasks, pk=pk, owner=request.user)
    
    try:
        task.delete()
        messages.success(request, 'Xóa tác vụ thành công.')
        return redirect('project_detail', project_pk)
    
    except DatabaseError:
        logger.exception('Lỗi khi xóa task %s.', pk)
        messages.error(request, 'Đã xảy ra lỗi khi xóa, vui lòng thử lại.')
        return redirect('project_detail', project_pk)
    
@login_required
@require_POST
def change_task_status(request, project_pk, pk):
    project = get_user_project(request.user, project_pk)
    task = get_object_or_404(project.tasks, pk=pk, owner=request.user)
    form = TaskStatusForm(request.POST, instance=task)
    
    if form.is_valid():
        try:
            task = form.save(commit=False)
            task.save(update_fields=['status', 'updated_at'])
            messages.success(request, 'Thay đổi trạng thái thành công.')
            
        except DatabaseError:
            logger.exception('Lỗi khi thay đổi status task %s.', pk)
            messages.error(request, 'Thay đổi trạng thái thất bại, vui lòng thử lại.')
    else:
        messages.error(request, 'Trạng thái không hợp lệ.')
    
    return redirect('task_detail', project_pk, pk)

@login_required
@require_POST
def change_task_priority(request, project_pk, pk):
    project = get_user_project(request.user, project_pk)
    task = get_object_or_404(project.tasks, pk=pk, owner=request.user)
    form = TaskPriorityForm(request.POST, instance=task)
    
    if form.is_valid():
        try:
            task = form.save(commit=False)
            task.save(update_fields=['priority', 'updated_at'])
            messages.success(request, 'Thay đổi mức độ ưu tiên thành công.')
            
        except DatabaseError:
            logger.exception('Lỗi khi thay đổi priority task %s.', pk)
            messages.error(request, 'Thay đổi thất bại, vui lòng thử lại.')
    else:
        messages.error(request, 'Mức độ ưu tiên không hợp lệ.')
        
    return redirect('task_detail', project_pk, pk)
            