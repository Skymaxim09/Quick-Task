from django.shortcuts import render, redirect, get_object_or_404, get_list_or_404
from django.db import transaction, DatabaseError, OperationalError
from django.db.models import Q, Case, Value, When, IntegerField
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.dateparse import parse_date

from .models import Project, ProjectMember, Task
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
    return render(request, 'project/project_create.html', {'form': form})

# Project get detail views
@login_required
def get_project(request, pk):
    priority_order = Case(
        When(priority=Task.PriorityChoice.HIGH, then=Value(1)),
        When(priority=Task.PriorityChoice.MEDIUM, then=Value(2)),
        When(priority=Task.PriorityChoice.LOW, then=Value(3)),
        output_field=IntegerField(),
    )
    
    project = get_object_or_404(
        Project.objects.select_related('project_owner').filter(
            Q(project_owner=request.user) | Q(member=request.user) # Only member or owner can see project
        ).distinct(), pk=pk
    )
    usernames = project.member.values_list('username', flat=True) # list of member's username
    tasks = project.tasks.select_related('owner').order_by(priority_order, 'due_date')
    return render(request, 'project/project_detail.html', {
        'project': project, 'usernames': usernames, 'tasks': tasks
    })

# Project get list views

SORT_OPTIONS = {
    'due': ('due_date', 'title'),
    'name_asc': ('title',),
    'name_desc': ('-title',),
}

def _parse_date(value):
    try:
        return parse_date(value)
    except ValueError:
        return None

@login_required
def get_project_list(request):
    projects = (
        Project.objects
        .filter(Q(project_owner=request.user) | Q(member=request.user))
        .select_related('project_owner')
        .distinct()
    ) # Only project that user is its owner or member

    q = request.GET.get('q', '').strip()
    due_from = _parse_date(request.GET.get('due_from', ''))
    due_to = _parse_date(request.GET.get('due_to', ''))
    selected_statuses = [s for s in request.GET.getlist('status') if s in Project.StatusChoice.values]
    sort = request.GET.get('sort', 'due')
    if sort not in SORT_OPTIONS:
        sort = 'due'

    if q:
        projects = projects.filter(title__icontains=q)
    if due_from:
        projects = projects.filter(due_date__gte=due_from)
    if due_to:
        projects = projects.filter(due_date__lte=due_to)
    if selected_statuses:
        projects = projects.filter(status__in=selected_statuses)
    projects = projects.order_by(*SORT_OPTIONS[sort])

    return render(request, 'project/project_list.html', {
        'projects': projects,
        'q': q,
        'due_from': due_from.isoformat() if due_from else '',
        'due_to': due_to.isoformat() if due_to else '',
        'selected_statuses': selected_statuses,
        'sort': sort,
        'filter_count': bool(due_from) + bool(due_to) + len(selected_statuses),
    })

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
                    return render(request, 'project/project_update.html', {'form': form})
                
                if form.has_changed():
                    # Only update fields that have changed
                    project.save(update_fields=[*form.changed_data, 'updated_at'])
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
    return render(request, 'project/project_update.html', {'form': form})
        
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
    # return render(request, 'project/project_update.html', {'form': form})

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
    return redirect('project_list')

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
        
