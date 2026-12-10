from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction, DatabaseError, OperationalError
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .models import Project, ProjectMember
from .forms import ProjectForm, ProjectStatusForm, ProjectAddMemberForm

import logging

logger = logging.getLogger(__name__) # Logging, this log in terminal where runserver

# Project CRUD Views 
# Project create views
@login_required
def create_project(request):
    form = ProjectForm(request.POST or None)
    
    if request.method == 'POST' and form.is_valid():
        project = form.save(commit=False) # create python object in request, no save in db
        project.project_owner = request.user
        
        try: 
            with transaction.atomic():
                project.save() # insert python object into db
                ProjectMember.objects.create(project=project, user=request.user) # create m2m
            messages.success(request, 'Tạo dự án thành công.')
            return redirect('project_detail', pk=project.pk)
        
        except DatabaseError:
            logger.exception('Lỗi khi tạo project.')
            form.add_error(None, 'Đã có lỗi xảy ra, vui lòng thử lại.')
            
    return render(request, 'project_create.html', {'form': form})

# Project get detail views
@login_required
def get_project(request, pk):
    project = get_object_or_404(
        Project.objects.select_related('project_owner'),
        pk=pk, member=request.user # Only member or owner can see project
    )
    usernames = project.member.values_list('username', flat=True) # list of member's username
    
    status_form = ProjectStatusForm(instance=project)
    member_form = ProjectAddMemberForm(project=project)
    
    return render(request, 'project_detail.html', {
        'project': project, 
        'usernames': usernames,
        'status_form': status_form,
        'member_form': member_form
    })
    
# Project get list views
@login_required
def get_project_list(request):
    projects = Project.objects.filter(
        member=request.user # Only project that user is its owner or member
    )
    return render(request, 'project_list.html', {'projects': projects})

# Project update views
@login_required
def update_project(request, pk):
    if request.method == 'POST':
        try:
            with transaction.atomic():
                
                project = get_object_or_404(
                    Project.objects.select_for_update(nowait=True),
                    pk=pk, project_owner=request.user
                ) # Fix race condition error
                
                form = ProjectForm(request.POST, instance=project)
                
                if not form.is_valid():
                    return render(request, 'project_update.html', {'form': form})
                
                if form.has_changed():
                    project.save(update_fields=form.changed_data) # Only update fields that have changed
                    messages.success(request, 'Chỉnh sửa dự án thành công.')
                return redirect('project_detail', pk=pk)
            
        except OperationalError:
            logger.warning('Nhiều request chỉnh sửa project %s cùng lúc.', pk)
            messages.warning(request, 'Dự án đang được chỉnh sửa, vui lòng chờ và thử lại')
            return redirect('project_update', pk=pk)
        
        except DatabaseError:
            logger.exception('Lỗi khi chỉnh sửa project %s.', pk)
            messages.error(request, 'Hệ thống đang bận hoặc có lỗi lúc lưu.')
            return redirect('project_update', pk=pk)
        
    project = get_object_or_404(Project, pk=pk, project_owner=request.user)
    form = ProjectForm(instance=project)
    return render(request, 'project_update.html', {'form': form})
        
    # project = get_object_or_404(
    #     Project, pk=pk, project_owner=request.user
    # )
    # form = ProjectForm(request.POST or None, instance=project)
    # if request.method == 'POST' and form.is_valid():
    #     try:
    #         if form.has_changed():
    #             project.save(update_fields=form.changed_data)
    #             messages.success(request, 'Chỉnh sửa dự án thành công.')
    #         return redirect('project_detail', pk=pk)
    #     except DatabaseError:
    #         logger.exception('Lỗi khi sửa project.')
    #         form.add_error(None, 'Hệ thống đang bận, vui lòng chờ và thử lại sau.')
    # return render(request, 'project_update.html', {'form': form})

# Project delete views
@login_required
@require_POST
def delete_project(request, pk):
    # Only owner can delete
    project = get_object_or_404(Project, pk=pk, project_owner=request.user)
    
    try:
        project.delete()
        
    except DatabaseError:
        logger.exception('Lỗi khi xóa project.')
        messages.error(request, 'Xóa dự án thất bại.')
        return redirect('project_detail', pk=pk)
    
    messages.success(request, 'Xóa dự án thành công.')
    return redirect('home')

# Project change status views
@login_required
@require_POST
def change_project_status(request, pk):
    project = get_object_or_404(
        Project, pk=pk, project_owner=request.user
    )
    form = ProjectStatusForm(request.POST, instance=project)
    
    if form.is_valid():
        try:
            form.save()
            messages.success(request, 'Thay đổi trạng thái thành công.')
        
        except DatabaseError:
            logger.exception('Lỗi khi thay đổi status project %s.', pk)
            messages.error(request, 'Thay đổi trạng thái thất bại vui lòng thử lại.')
            
    else:
        messages.error(request, 'Trạng thái không hợp lệ.')
        
    return redirect('project_detail', pk=pk)

# Project add member views
@login_required
@require_POST
def add_project_member(request, pk):
    project = get_object_or_404(
        Project, pk=pk, project_owner=request.user
    )
    form = ProjectAddMemberForm(request.POST, project=project)
    
    if form.is_valid():
        try:
            form.save()
            messages.success(request, 'Đã thêm thành viên thành công.')
            
        except DatabaseError:
            logger.exception('Lỗi khi thêm thành viên ở project %s.', pk)
            messages.error(request, 'Thêm thành viên thất bại, vui lòng thử lại.')
            
    else:
        messages.error(request, form.errors['email'][0])
        
    return redirect('project_detail', pk=pk)     

# Project remove member views
@login_required
@require_POST
def remove_project_member(request, pk, username):
    project = get_object_or_404(
        Project, pk=pk, project_owner=request.user
    )       
    member = get_object_or_404(
        ProjectMember, user__username=username, project=project
    )
    
    # Owner can't remove themselves from the member list
    if member.user_id == project.project_owner_id:
        messages.error(request, 'Owner không thể tự xóa chính mình.')
        return redirect('project_detail', pk=pk)
    
    try:    
        member.delete()
        messages.success(request, f'Xóa thành viên {username} thành công.')
        
    except DatabaseError:
        logger.exception('Lỗi khi xóa member ở project %s.', pk)
        messages.error(request, 'Xóa thành viên thất bại.')
    
    return redirect('project_detail', pk=pk)
        
